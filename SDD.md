這是一份根據您的 PRD 內容所編寫的**精簡版系統設計文件 (SDD)**。這份文件專為初學者設計，採用 **Python + Streamlit + SQLite** 的技術棧，旨在透過 AI 輔助開發，快速建立一個可運作的 MVP（最小可行性產品）。

---

# 水果成本管理系統 (Fruit Cost Management System) - 系統設計文件 (SDD)

## 1. 簡介

### 1.1 專案概述
本專案旨在開發一個輕量級的 Web 應用程式，協助水果零售商將碎片化的 Excel 進貨資料轉化為結構化數據。系統提供歷史價格追蹤、供應商對比及成本趨勢分析，解決傳統紙本或 Excel 記錄難以回溯與分析的問題。

### 1.2 系統目標
*   **數據自動化匯入**：透過上傳 Excel 檔案自動更新資料庫。
*   **成本趨勢可視化**：以折線圖呈現單一品項的進價走勢。
*   **供應商效能評鑑**：橫向對比不同供應商的報價競爭力。
*   **資料防重機制**：自動識別並攔截重複的進貨紀錄。
*   **響應式介面**：確保在手機與桌面瀏覽器均能流暢操作。

### 1.3 技術選型
*   **程式語言**：Python 3.9+
*   **Web UI 框架**：**Streamlit** (適合數據呈現，無需編寫 HTML/CSS/JS)
*   **資料處理**：Pandas, Openpyxl
*   **資料庫**：SQLite (單一檔案，無需安裝資料庫伺服器)
*   **資料庫 ORM**：SQLAlchemy

---

## 2. 系統架構與運作流程

### 2.1 整體架構
```
[使用者瀏覽器] <---> [Streamlit Web UI (app.py)] <---> [業務邏輯層 (logic.py)]
                                                       |
                                            [SQLAlchemy ORM (models.py)]
                                                       |
                                              [SQLite 資料庫 (fruit_cost.db)]
```

### 2.2 運作流程詳解
1.  **資料準備**：使用者準備標準格式的進貨 Excel 檔案。
2.  **上傳解析**：使用者透過 Streamlit 介面上傳檔案，後端使用 Pandas 解析內容。
3.  **預覽與校驗**：系統顯示解析結果，檢查是否有格式錯誤或重複資料。
4.  **寫入存儲**：使用者確認後，SQLAlchemy 將數據持久化至 SQLite。
5.  **數據分析**：使用者切換至「趨勢分析」或「供應商對比」頁面，系統從資料庫撈取數據並產生圖表。

---

## 3. 核心模組設計

| 模組名稱 | 檔案名稱 | 職責 | 核心功能 |
| :--- | :--- | :--- | :--- |
| **資料模型** | `models.py` | 定義資料庫結構 | 定義 Item, Supplier, PurchaseRecord 類別 |
| **資料庫核心** | `database.py` | 管理資料庫連接 | 建立 Engine、Session，初始化資料表 |
| **業務邏輯** | `logic.py` | 處理數據運算與 Excel 解析 | Excel 校驗、重複檢查、統計指標計算 |
| **介面主程式** | `app.py` | 構建 Web UI 與互動頁面 | 導覽列、檔案上傳、圖表渲染、搜尋過濾 |

---

## 4. 資料庫設計

### 4.1 資料庫選型：SQLite
選用 SQLite 是因為其零配置、免安裝且為單一檔案的特性，極度適合 MVP 階段與個人開發環境，且能滿足水果零售商的資料量需求。

### 4.2 資料表設計

#### Table: `items` (水果品項表)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
| :--- | :--- | :--- | :--- |
| id | INTEGER | 唯一識別碼 | PK, 自動遞增 |
| name | VARCHAR | 水果標準名稱 | 唯一值 (如：富士蘋果) |
| category | VARCHAR | 分類名稱 | 如：進口水果 |
| unit | VARCHAR | 標準單位 | 如：公斤、箱 |

#### Table: `suppliers` (供應商表)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
| :--- | :--- | :--- | :--- |
| id | INTEGER | 唯一識別碼 | PK, 自動遞增 |
| name | VARCHAR | 供應商名稱 | 唯一值 |
| contact | VARCHAR | 聯絡電話 | 可為空 |

#### Table: `purchase_records` (進貨紀錄表)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
| :--- | :--- | :--- | :--- |
| id | INTEGER | 唯一識別碼 | PK, 自動遞增 |
| purchase_date | DATE | 進貨日期 | |
| item_id | INTEGER | 關聯水果 ID | FK -> items.id |
| supplier_id | INTEGER | 關聯供應商 ID | FK -> suppliers.id |
| unit_price | FLOAT | 進貨單價 | |
| quantity | FLOAT | 進貨數量 | |
| total_amount | FLOAT | 總金額 | 自動計算 (單價*數量) |
| unique_key | VARCHAR | 防重組合鍵 | (日期+供應商+水果) 的 Hash |

---

## 5. 使用者介面與互動規劃

### 5.1 頁面結構
1.  **儀表板 (Dashboard)**：顯示本月支出、漲幅最高的品項、近期進貨紀錄。
2.  **進貨管理 (Import)**：Excel 拖拽上傳區、資料預覽表格、匯入按鈕。
3.  **趨勢分析 (Trends)**：水果品項下拉選單、時間區間選取、價格走勢折線圖。
4.  **供應商對比 (Suppliers)**：供應商列表、特定品項的各家報價對比。
5.  **基礎資料管理 (Settings)**：管理水果品項名稱與分類。

### 5.2 核心互動流程
*   **匯入流程**：上傳 Excel -> 系統顯示「成功讀取 X 筆，Y 筆重複」 -> 使用者按「確認寫入」 -> 更新資料庫。
*   **查詢流程**：點選「趨勢分析」 -> 輸入「愛文芒果」 -> 頁面即時更新圖表。

---

## 6. 功能函數說明

| 函數名稱 | 輸入 | 輸出 | 職責 |
| :--- | :--- | :--- | :--- |
| `process_excel(file)` | Excel 檔案物件 | DataFrame | 使用 Pandas 讀取並清洗數據，標註異常欄位 |
| `check_duplicates(records)` | 紀錄列表 | 過濾後的列表 | 對比資料庫，移除已存在的 unique_key 紀錄 |
| `get_price_history(item_id)` | 水果 ID | Time-series 數據 | 提取特定品項的歷史價格，供圖表渲染 |
| `calculate_metrics()` | 無 | 統計數值 | 計算本月總支出、漲跌幅比例 |

---

## 7. 錯誤處理策略

| 錯誤情境 | 處理策略 | UI 呈現 |
| :--- | :--- | :--- |
| **Excel 欄位不符** | 檢查必要欄位（日期、品項、單價）是否存在 | 顯示紅色警告標籤，指出缺失欄位 |
| **重複匯入** | 透過 `unique_key` 比對資料庫 | 提示「偵測到 Z 筆重複紀錄，已自動忽略」 |
| **資料庫連線失敗** | 捕獲 SQLAlchemy 異常 | 顯示「資料庫存取失敗，請檢查本地檔案權限」 |
| **無數據查詢** | 處理搜尋結果為空的情況 | 顯示「查無資料，請先匯入進貨紀錄」 |

---

## 8. 實作路徑 (Implementation Roadmap)

### 8.1 環境建置與依賴安裝
```bash
# 建立專案資料夾
mkdir fruit_cost_system
cd fruit_cost_system

# 建立虛擬環境
python -m venv venv
# Windows 啟動: .\venv\Scripts\activate
# macOS/Linux 啟動: source venv/bin/activate

# 安裝依賴
pip install pandas streamlit openpyxl sqlalchemy plotly
```

**requirements.txt:**
```text
pandas
streamlit
openpyxl
SQLAlchemy
plotly
```

### 8.2 第一階段：資料庫模組開發 (`models.py`, `database.py`)
1.  定義 SQLAlchemy 模型。
2.  實作 `init_db()` 函數，確保系統啟動時 SQLite 檔案已正確初始化。

### 8.3 第二階段：業務邏輯與匯入功能 (`logic.py`)
1.  實作 `Pandas` 讀取邏輯。
2.  編寫 `unique_key` 生成算法。
3.  實作 CRUD (增刪改查) 函數。

### 8.4 第三階段：使用者介面開發 (`app.py`)
1.  使用 `st.sidebar` 建立導覽選單。
2.  開發「檔案上傳」區塊。
3.  使用 `st.line_chart` 或 `plotly` 繪製價格趨勢圖。
4.  開發「儀表板」統計指標區塊。

### 8.5 測試與驗證
1.  準備測試用 Excel 檔案，包含正常資料、重複資料、缺失欄位資料。
2.  驗證資料匯入後，SQLite 檔案是否正確更新。
3.  檢查手機端瀏覽器開啟 Localhost 時的排版是否正常。

### 8.6 部署與運行說明
在本機環境啟動系統：
```bash
streamlit run app.py
```
啟動後，瀏覽器會自動開啟 `http://localhost:8501`。

---

**[文件結束]**