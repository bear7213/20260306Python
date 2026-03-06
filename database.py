from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base

# 使用 SQLite 作為資料庫，存檔名為 fruit_cost.db
DB_URL = 'sqlite:///fruit_cost.db'

# 建立 Engine，check_same_thread=False 適用於 Streamlit 的多執行緒環境
engine = create_engine(DB_URL, connect_args={"check_same_thread": False})

# 建立 SessionLocal
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """初始化資料庫，若資料表不存在則建立"""
    Base.metadata.create_all(bind=engine)

def get_session():
    """傳回一個新的資料庫 Session"""
    return SessionLocal()
