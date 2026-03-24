from fastapi import APIRouter, HTTPException, status, Depends   
from sqlalchemy.orm import Session
from app.db.session import get_db_session
from typing import Annotated
from app.services.category_service import CategoryService
from app.core.security import get_current_user
from app.schemas.categories_schema import CategoryCreate


router = APIRouter(prefix="/categories", tags=["categories"])

def get_category_service(db_session: Annotated[Session, Depends(get_db_session)]):
    return CategoryService(db_session)

@router.post("/add")
def add_category(request_data: CategoryCreate,
                 category_service: Annotated[CategoryService, Depends(get_category_service)],
                 owner_user: Annotated[dict, Depends(get_current_user)]
                 ):
    owner_user_id = owner_user["user_id"]
    return category_service.add_category(request_data.category_name, owner_user_id)