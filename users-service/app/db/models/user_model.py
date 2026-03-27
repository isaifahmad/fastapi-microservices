from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, Boolean, String, DateTime, Date
from sqlalchemy.sql import func

ORM_BASE = declarative_base() 

class UserIdentity(ORM_BASE):
    __tablename__ = "user_identity"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String)
    last_name = Column(String)
    date_of_birth = Column(Date)
    activate_status = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class UserPreferences(ORM_BASE):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    email_enabled = Column(Boolean, default=True)
    sms_enabled = Column(Boolean, default=False)   
    whatsapp_enabled = Column(Boolean, default=False) 
    in_app_enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())