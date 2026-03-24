from pydantic import BaseModel, Field
from datetime import datetime

class ProductCreate(BaseModel):
    product_name: str = Field(..., example="Smartphone")
    category_id: int = Field(..., example=1)
    company_id: int = Field(..., example=1)
    price: float = Field(..., example=299.99)
    product_code: str = Field(..., example="SPH-001")
    brand: str = Field(..., example="TechBrand")
    product_release_date: datetime = Field(..., example="2023-01-01T00:00:00Z")
    product_expiry_date: datetime = Field(..., example="2025-01-01T00:00:00Z")
    product_version: str = Field(..., example="1.0")
    product_description: str = Field(..., example="A high-quality smartphone with advanced features.") 

class ProductRecords(BaseModel):
    id: int
    product_name: str
    category_id: int
    price: float
    product_code: str
    brand: str
    product_release_date: datetime
    product_expiry_date: datetime
    product_version: str
    product_description: str
    is_active: bool
    is_available: bool
    created_at: datetime
    updated_at: datetime
