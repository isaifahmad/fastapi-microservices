from pydantic import BaseModel, Field
from datetime import datetime

class CategoryCreate(BaseModel):
    category_name: str = Field(..., example="Electronics")

class CategoryUpdate(BaseModel):
    category_name: str = Field(..., example="Updated Electronics")
    owner_user_id: int = Field(..., example=1)

class CategoryRecords(BaseModel):
    id: int
    category_name: str
    owner_user_id: int
    activate_status: bool
    created_at: datetime
    updated_at: datetime


