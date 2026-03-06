from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class Item(Base):
    """水果品項表"""
    __tablename__ = 'items'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
    category = Column(String)
    unit = Column(String)
    
    # 關聯
    purchase_records = relationship("PurchaseRecord", back_populates="item")

class Supplier(Base):
    """供應商表"""
    __tablename__ = 'suppliers'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
    contact = Column(String)
    
    # 關聯
    purchase_records = relationship("PurchaseRecord", back_populates="supplier")

class PurchaseRecord(Base):
    """進貨紀錄表"""
    __tablename__ = 'purchase_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    purchase_date = Column(Date, nullable=False)
    item_id = Column(Integer, ForeignKey('items.id'), nullable=False)
    supplier_id = Column(Integer, ForeignKey('suppliers.id'), nullable=False)
    unit_price = Column(Float, nullable=False)
    quantity = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)
    unique_key = Column(String, unique=True, nullable=False) # 防重組合鍵
    
    # 關聯
    item = relationship("Item", back_populates="purchase_records")
    supplier = relationship("Supplier", back_populates="purchase_records")
