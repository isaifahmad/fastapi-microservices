from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func

ORM_BASE = declarative_base() 

class Categories(ORM_BASE): 
    __tablename__ = "categories" 

    id = Column(Integer, primary_key=True, index=True) 
    category_name = Column(String, unique=True, index=True) 
    owner_user_id = Column(Integer, index=True)
    activate_status = Column(Boolean, default=True) 
    created_at = Column(DateTime(timezone=True), server_default=func.now()) 
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())