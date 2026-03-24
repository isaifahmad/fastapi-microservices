from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional
from datetime import datetime, date

class ProductRecord(BaseModel):
    id: int
    product_name: str
    category_id: int
    category_name: Optional[str] = None
    owner_user_id: int
    product_code: Optional[str] = None
    price: Optional[float] = None
    company_id: Optional[int] = None
    brand: Optional[str] = None
    product_description: Optional[str] = None
    product_release_date: date | None = None
    product_expiry_date: date | None = None
    is_available: Optional[bool] = None
    is_active: Optional[bool] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(extra="ignore")

class ProductResponse(BaseModel):
    product: List[ProductRecord] | None = None

    model_config = ConfigDict(extra="ignore")

class MyProductResponse(BaseModel):
    products: List[ProductRecord] | None = None

    user_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    date_of_birth: date | None = None
    total_products: int = 0