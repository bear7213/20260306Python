import pandas as pd
import os

def create_sample_excel():
    data = {
        '進貨日期': [
            '2023-10-01', '2023-10-05', '2023-10-10', 
            '2023-10-15', '2023-10-20', '2023-10-25',
            '2023-11-01', '2023-11-05', '2023-11-10'
        ],
        '供應商': [
            '老王水果', '小李批發', '老王水果', 
            '阿明果菜', '小李批發', '老王水果',
            '老王水果', '阿管批發', '小李批發'
        ],
        '水果名稱': [
            '愛文芒果', '愛文芒果', '富士蘋果', 
            '富士蘋果', '富士蘋果', '金鑽鳳梨',
            '愛文芒果', '金鑽鳳梨', '富士蘋果'
        ],
        '單價': [100, 95, 50, 55, 48, 80, 110, 75, 52],
        '重量': [10, 20, 100, 80, 120, 50, 15, 60, 90]
    }
    
    df = pd.DataFrame(data)
    filename = 'sample_purchase.xlsx'
    df.to_excel(filename, index=False)
    print(f"成功建立測試檔案：{os.path.abspath(filename)}")

if __name__ == "__main__":
    try:
        create_sample_excel()
    except ImportError:
        print("錯誤：請先安裝 pandas 與 openpyxl 套件。")
