from fastapi import APIRouter, Depends
from app.services.product_service import ProductService
from sqlalchemy.orm import Session
from app.db.session import get_db_session
from typing import Annotated
from app.core.security import get_current_user
from app.schemas.product_schema import ProductCreate
router = APIRouter(prefix="/products", tags=["products"])

def get_product_service(db_session: Annotated[Session, Depends(get_db_session)]):
    return ProductService(db_session)

@router.post("/add")
def add_product(request_data: ProductCreate,
                product_service: Annotated[ProductService, Depends(get_product_service)], 
                owner_user: Annotated[dict, Depends(get_current_user)]
                ):
    owner_user_id = owner_user["user_id"]
    payload = request_data.model_dump()
    payload["owner_user_id"] = owner_user_id


    return product_service.add_product(**payload)

@router.get("/list")
def list_products(
                  product_service: Annotated[ProductService, Depends(get_product_service)],
                  page: int = 1, 
                  limit: int = 10,
                  ):
    
    return product_service.get_all_products(page=page, limit=limit)

@router.get("/")
def get_products_by_user(owner_user_id: int, 
                         product_service: Annotated[ProductService, Depends(get_product_service)]):
    return product_service.get_products_by_owner(owner_user_id=owner_user_id)
    
