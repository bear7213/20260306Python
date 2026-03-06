import pandas as pd
import hashlib
from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy import func
from models import Item, Supplier, PurchaseRecord
from database import get_session

def generate_unique_key(purchase_date, supplier_name, item_name):
    """產生成唯一的組合鍵以防止重複匯入"""
    raw_str = f"{purchase_date}_{supplier_name}_{item_name}"
    return hashlib.md5(raw_str.encode('utf-8')).hexdigest()

def process_excel(file):
    """
    解析上傳的 Excel 檔案。
    傳回: (DataFrame, ErrorMessage)
    """
    try:
        df = pd.read_excel(file)
        required_cols = ['進貨日期', '供應商', '水果名稱', '單價', '重量']
        
        # 檢查必備欄位
        if not all(col in df.columns for col in required_cols):
            return None, f"Excel 欄位不符。需要: {', '.join(required_cols)}"
        
        # 基本資料清洗
        df['進貨日期'] = pd.to_datetime(df['進貨日期']).dt.date
        df['單價'] = pd.to_numeric(df['單價'], errors='coerce')
        df['重量'] = pd.to_numeric(df['重量'], errors='coerce')
        
        # 移除有空值的關鍵欄位
        df = df.dropna(subset=['進貨日期', '供應商', '水果名稱', '單價', '重量'])
        
        # 計算總價
        df['總金額'] = df['單價'] * df['重量']
        
        return df, None
    except Exception as e:
        return None, f"讀取 Excel 失敗: {str(e)}"

def save_to_db(df):
    """將 DataFrame 資料寫入資料庫"""
    session = get_session()
    new_count = 0
    dup_count = 0
    
    try:
        for _, row in df.iterrows():
            item_name = str(row['水果名稱']).strip()
            supplier_name = str(row['供應商']).strip()
            p_date = row['進貨日期']
            u_key = generate_unique_key(p_date, supplier_name, item_name)
            
            # 1. 檢查紀錄是否重複 (Unique Key)
            if session.query(PurchaseRecord).filter_by(unique_key=u_key).first():
                dup_count += 1
                continue
            
            # 2. 獲取或建立 Item
            item = session.query(Item).filter_by(name=item_name).first()
            if not item:
                item = Item(name=item_name)
                session.add(item)
                session.flush() # 取得新 ID
            
            # 3. 獲取或建立 Supplier
            supplier = session.query(Supplier).filter_by(name=supplier_name).first()
            if not supplier:
                supplier = Supplier(name=supplier_name)
                session.add(supplier)
                session.flush() # 取得新 ID
            
            # 4. 建立進貨紀錄
            record = PurchaseRecord(
                purchase_date=p_date,
                item_id=item.id,
                supplier_id=supplier.id,
                unit_price=float(row['單價']),
                quantity=float(row['重量']),
                total_amount=float(row['總金額']),
                unique_key=u_key
            )
            session.add(record)
            new_count += 1
            
        session.commit()
        return new_count, dup_count
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

def get_dashboard_metrics():
    """計算儀表板顯示的統計數據"""
    session = get_session()
    try:
        today = date.today()
        first_day_of_month = date(today.year, today.month, 1)
        
        # 本月總支出
        month_total = session.query(func.sum(PurchaseRecord.total_amount))\
            .filter(PurchaseRecord.purchase_date >= first_day_of_month).scalar() or 0
            
        # 總品項數
        item_count = session.query(Item).count()
        
        # 總供應商數
        supplier_count = session.query(Supplier).count()
        
        # 最近 5 筆紀錄 (Join Item and Supplier)
        recent_records = session.query(PurchaseRecord).order_by(PurchaseRecord.purchase_date.desc()).limit(5).all()
        recent_data = []
        for r in recent_records:
            recent_data.append({
                "日期": r.purchase_date,
                "水果": r.item.name,
                "供應商": r.supplier.name,
                "單價": r.unit_price,
                "重量": r.quantity,
                "總額": r.total_amount
            })
            
        return {
            "month_total": month_total,
            "item_count": item_count,
            "supplier_count": supplier_count,
            "recent_data": pd.DataFrame(recent_data)
        }
    finally:
        session.close()

def get_item_list():
    """獲取所有水果品項清單"""
    session = get_session()
    try:
        return [item.name for item in session.query(Item).order_by(Item.name).all()]
    finally:
        session.close()

def get_price_history(item_name):
    """獲取特定品項的歷史價格資料"""
    session = get_session()
    try:
        data = session.query(PurchaseRecord).join(Item).filter(Item.name == item_name)\
            .order_by(PurchaseRecord.purchase_date).all()
        
        history = []
        for r in data:
            history.append({
                "日期": r.purchase_date,
                "單價": r.unit_price,
                "供應商": r.supplier.name
            })
        return pd.DataFrame(history)
    finally:
        session.close()

def get_supplier_comparison(item_name):
    """對比各供應商對特定品項的最近一次報價與歷史最低價"""
    session = get_session()
    try:
        # 找出該品項的所有進貨紀錄
        records = session.query(PurchaseRecord).join(Item).filter(Item.name == item_name).all()
        
        if not records:
            return pd.DataFrame()
            
        # 使用 Pandas 處理對比邏輯較為方便
        df = pd.DataFrame([{
            "供應商": r.supplier.name,
            "單價": r.unit_price,
            "日期": r.purchase_date
        } for r in records])
        
        # 分組計算
        last_price = df.sort_values('日期').groupby('供應商').last().reset_index()
        min_price = df.groupby('供應商')['單價'].min().reset_index().rename(columns={'單價': '歷史最低價'})
        
        comparison = pd.merge(last_price, min_price, on='供應商')
        comparison = comparison.rename(columns={'單價': '最近一次進價', '日期': '最近進貨日'})
        
        return comparison[['供應商', '最近一次進價', '最近進貨日', '歷史最低價']]
    finally:
        session.close()

def get_price_warnings():
    """找出本週（或最近兩次進貨間）單價漲幅超過 15% 的品項"""
    session = get_session()
    try:
        warnings = []
        items = session.query(Item).all()
        for item in items:
            # 取得該品項最近 2 筆進貨紀錄
            records = session.query(PurchaseRecord).filter_by(item_id=item.id)\
                .order_by(PurchaseRecord.purchase_date.desc()).limit(2).all()
            
            if len(records) >= 2:
                latest = records[0].unit_price
                prev = records[1].unit_price
                if prev > 0:
                    change = (latest - prev) / prev
                    if change > 0.15:
                        warnings.append({
                            "水果": item.name,
                            "漲幅": f"{change*100:.1f}%",
                            "最新單價": latest,
                            "上次單價": prev,
                            "日期": records[0].purchase_date
                        })
        return pd.DataFrame(warnings)
    finally:
        session.close()

def update_item_category(item_name, category):
    """更新水果品項的分類"""
    session = get_session()
    try:
        item = session.query(Item).filter_by(name=item_name).first()
        if item:
            item.category = category
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()
