from pydantic import BaseModel, Field
from datetime import date

class UserCreate(BaseModel):
    username: str = Field(min_length=5)
    password: str = Field(min_length=8)
    first_name: str | None = None
    last_name: str | None = None
    date_of_birth: date | None = None

class UserUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    date_of_birth: date | None = None
    password: str = Field(min_length=8) 

class UserList(BaseModel):
    id: int
    username: str
    first_name: str | None = None
    last_name: str | None = None
    date_of_birth: date | None = None

class UserPreferenceCreate(BaseModel):
    email_enabled: bool = True
    sms_enabled: bool = False
    whatsapp_enabled: bool = False
    in_app_enabled: bool = True
