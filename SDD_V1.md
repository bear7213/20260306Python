# 水果成本管理系統 (Fruit Cost Management System) - 系統設計文件 (SDD_V1)

---

## 1. 系統架構圖 (Architecture)
系統採用四層架構，確保職責分離與易於維護：

```
[使用者瀏覽器] <---> [Streamlit Web UI (app.py)] <---> [業務邏輯層 (logic.py)]
                                                       |
                                            [SQLAlchemy ORM (models.py)]
                                                       |
                                              [SQLite 資料庫 (fruit_cost.db)]
```

## 2. 模組職責說明 (Modules)

| 模組名稱 | 檔案名稱 | 職責 | 關鍵函數 |
| :--- | :--- | :--- | :--- |
| **介面主程式** | `app.py` | 管理 Streamlit 頁面導覽、圖表渲染與使用者互動，並透過 HTML/CSS 注入優化版面。 | `st.line_chart`, `st.markdown(css)` |
| **主題設定** | `config.toml` | 位於 `.streamlit/` 目錄，定義系統全域的顏色、背景與字體。 | `primaryColor` |
| **業務邏輯層** | `logic.py` | 負責 Excel 解析、資料庫寫入、數據運算與異常偵測。 | `process_excel`, `save_to_db` |
| **資料模型層** | `models.py` | 定義 SQLAlchemy 資料庫實體（Items, Suppliers, Records）。 | `Base`, `Item`, `PurchaseRecord` |
| **資料庫核心** | `database.py` | 管理 SQLite 連線與資料表初始化。 | `init_db`, `SessionLocal` |

## 3. 資料庫設計 (Database Schema)

### 3.1 關聯式設計 (SQLite)

#### Table: `items` (水果品項)
*   `id`: INTEGER (PK)
*   `name`: VARCHAR (Unique, 如: 愛文芒果)
*   `category`: VARCHAR (分類)

#### Table: `suppliers` (供應商)
*   `id`: INTEGER (PK)
*   `name`: VARCHAR (Unique)

#### Table: `purchase_records` (進貨紀錄)
*   `id`: INTEGER (PK)
*   `purchase_date`: DATE
*   `item_id`: INTEGER (FK -> items.id)
*   `supplier_id`: INTEGER (FK -> suppliers.id)
*   `unit_price`: FLOAT (單價)
*   `quantity`: FLOAT (重量)
*   `total_amount`: FLOAT (單價 * 重量)
*   `unique_key`: VARCHAR (Unique, MD5 Hash)

## 4. 關鍵業務邏輯 (Key Logic)

### 4.1 資料防重機制 (Deduplication)
為避免同一批資料重複匯入，系統實作了 `unique_key` 生成算法：
*   **算法**：`MD5(進貨日期 + 供應商名稱 + 水果名稱)`
*   **用途**：在存入資料庫前檢查該 Hash 值是否已存在，若存在則略過匯入。

### 4.2 漲幅預警邏輯 (Price Warning)
*   **基準**：獲取特定品項最新的兩筆進貨單價。
*   **門檻**：漲幅 = `(最新單價 - 上次單價) / 上次單價`。
*   **觸發**：當漲幅大於 **0.15 (15%)** 時，系統會在儀表板顯示警告。

### 4.3 供應商效能對比 (Supplier Benchmarking)
*   透過 Pandas 對資料庫撈取的歷史紀錄進行分組運算 (`groupby`)。
*   橫向計算出該水果在不同供應商處的「歷史最低價」與「最近一次進價」。

## 5. 運行環境 (Environment)
*   **語言**：Python 3.9+ (推薦 3.11/3.13)
*   **虛擬環境**：內建 `venv` 隔離套件。
*   **啟動指令**：`streamlit run app.py`

---
**[SDD_V1 結束]**
