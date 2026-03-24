from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func

ORM_BASE = declarative_base() 

class Products(ORM_BASE): 
    __tablename__ = "products" 

    id = Column(Integer, primary_key=True, index=True) 
    category_id = Column(Integer, index=True)
    owner_user_id = Column(Integer)
    company_id = Column(Integer)
    product_name = Column(String)
    product_code = Column(String)
    brand = Column(String)
    price = Column(Integer, default=0)
    product_release_date = Column(DateTime(timezone=True), default=func.now())
    product_expiry_date = Column(DateTime(timezone=True), default=func.now())
    product_version = Column(String)
    product_description = Column(String)
    is_active = Column(Boolean, default=True) 
    is_available = Column(Boolean, default=True) 
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
