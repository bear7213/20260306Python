import streamlit as st
import logic
import pandas as pd
from database import init_db

# 初始化資料庫
init_db()

# 設定頁面資訊
st.set_page_config(
    page_title="水果成本管理系統",
    page_icon="🍎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定義 CSS 注入
st.markdown("""
    <style>
    /* 全域字體優化 */
    html, body, [class*="css"]  {
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    }
    
    /* 側邊欄配色優化 */
    [data-testid="stSidebar"] {
        background-color: #F8F9FB;
        border-right: 1px solid #EDF1F7;
    }
    
    /* 卡片式指標美化 */
    [data-testid="stMetricValue"] {
        color: #2ECC71;
        font-weight: 700;
    }
    
    /* 按鈕樣式美化 */
    div.stButton > button:first-child {
        background-color: #2ECC71;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    div.stButton > button:first-child:hover {
        background-color: #27AE60;
        box-shadow: 0 4px 12px rgba(46, 204, 113, 0.3);
    }
    
    /* 標題與副標題顏色調教 */
    h1, h2, h3 {
        color: #2C3E50;
    }
    </style>
    """, unsafe_allow_html=True)

# 側邊欄導覽
st.sidebar.title("🍎 水果成本管理")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "功能選單",
    ["儀表板", "進貨資料匯入", "縱向歷史趨勢", "供應商橫向對比", "品項管理"]
)

st.sidebar.markdown("---")
st.sidebar.info("這是一個為水果零售商設計的成本管理系統。")

# --- 1. 儀表板 (Dashboard) ---
if page == "儀表板":
    st.title("📊 系統儀表板")
    metrics = logic.get_dashboard_metrics()
    
    # 統計指標
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("本月累計採購額", f"NT$ {metrics['month_total']:,.0f}")
    with col2:
        st.metric("水果品項總數", metrics['item_count'])
    with col3:
        st.metric("合作供應商總數", metrics['supplier_count'])
    
    st.markdown("---")
    
    # 異常漲幅提醒 (PRD 要求)
    st.subheader("⚠️ 異常漲幅提醒 (漲幅 > 15%)")
    warnings_df = logic.get_price_warnings()
    if not warnings_df.empty:
        st.warning("偵測到以下品項價格大幅波動：")
        st.table(warnings_df)
    else:
        st.success("本週暫無品項出現異常漲幅。")

    st.markdown("---")
    
    # 最近進貨紀錄
    st.subheader("📅 最近進貨紀錄 (Top 5)")
    if not metrics['recent_data'].empty:
        st.dataframe(metrics['recent_data'], use_container_width=True)
    else:
        st.write("目前尚無任何進貨紀錄，請前往「進貨資料匯入」上傳資料。")

# --- 2. 進貨資料匯入 (Import) ---
elif page == "進貨資料匯入":
    st.title("📥 進貨資料匯入")
    st.markdown("""
    請上傳包含以下欄位的 Excel 檔案：
    `進貨日期`、`供應商`、`水果名稱`、`單價`、`重量`
    """)
    
    uploaded_file = st.file_uploader("選擇 Excel 檔案 (.xlsx, .xls)", type=["xlsx", "xls"])
    
    if uploaded_file is not None:
        df, error = logic.process_excel(uploaded_file)
        
        if error:
            st.error(error)
        else:
            st.success("檔案解析成功！")
            st.write("### 資料預覽 (前 10 筆)")
            st.dataframe(df.head(10), use_container_width=True)
            
            if st.button("確認寫入資料庫"):
                with st.spinner("正在寫入資料庫..."):
                    try:
                        new_count, dup_count = logic.save_to_db(df)
                        st.success(f"匯入完成！")
                        st.balloons()
                        st.write(f"- 新增紀錄：{new_count} 筆")
                        st.write(f"- 忽略重複：{dup_count} 筆")
                    except Exception as e:
                        st.error(f"寫入失敗：{str(e)}")

# --- 3. 縱向歷史趨勢 (Trends) ---
elif page == "縱向歷史趨勢":
    st.title("📈 縱向歷史趨勢分析")
    
    item_list = logic.get_item_list()
    if not item_list:
        st.warning("資料庫中尚無品項資料，請先匯入紀錄。")
    else:
        selected_item = st.selectbox("請選擇要分析的水果品項", item_list)
        
        if selected_item:
            history_df = logic.get_price_history(selected_item)
            
            if not history_df.empty:
                # 繪製圖表
                st.subheader(f"「{selected_item}」價格走勢")
                
                # 處理圖表顯示，將日期設為索引
                chart_data = history_df.copy()
                chart_data['日期'] = pd.to_datetime(chart_data['日期'])
                chart_data = chart_data.set_index('日期')
                
                st.line_chart(chart_data['單價'])
                
                st.subheader("詳細歷史清單")
                st.dataframe(history_df.sort_values('日期', ascending=False), use_container_width=True)
            else:
                st.write("查無此品項的歷史紀錄。")

# --- 4. 供應商橫向對比 (Suppliers) ---
elif page == "供應商橫向對比":
    st.title("⚖️ 供應商橫向價格對比")
    
    item_list = logic.get_item_list()
    if not item_list:
        st.warning("資料庫中尚無品項資料，請先匯入紀錄。")
    else:
        selected_item = st.selectbox("請選擇要對比的水果品項", item_list)
        
        if selected_item:
            comparison_df = logic.get_supplier_comparison(selected_item)
            
            if not comparison_df.empty:
                st.subheader(f"「{selected_item}」供應商報價對比")
                st.dataframe(comparison_df, use_container_width=True)
                
                # 簡單的柱狀圖對比
                st.bar_chart(comparison_df.set_index('供應商')['最近一次進價'])
            else:
                st.write("查無對比資料。")

# --- 5. 品項管理 (Settings/Items) ---
elif page == "品項管理":
    st.title("⚙️ 品項與基礎資料管理")
    
    item_list = logic.get_item_list()
    if item_list:
        st.subheader("現有品項列表")
        st.write(", ".join(item_list))
        
        st.markdown("---")
        st.subheader("更新品項分類")
        target_item = st.selectbox("選擇要分類的水果", item_list)
        category_name = st.text_input("輸入分類名稱 (例如：進口水果、在地水果)")
        
        if st.button("更新分類"):
            if logic.update_item_category(target_item, category_name):
                st.success(f"已將 「{target_item}」 歸類為 「{category_name}」")
            else:
                st.error("更新失敗")
    else:
        st.write("目前尚無品項資料。")
