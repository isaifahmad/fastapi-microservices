from dns import message
from fastapi import HTTPException, status
from sqlalchemy.orm import Session 
from passlib.context import CryptContext
from app.db.models.user_model import UserIdentity
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.services.password_service import PasswordService
from app.schemas.user_schema import UserUpdate
from app.schemas.product_schema import ProductRecord, ProductResponse, MyProductResponse
import logging
import httpx
from app.core.config import PRODUCT_SERVICE_BASE_URL


class UserService:

    db_session: Session
    password_service: PasswordService
   

    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.password_service = PasswordService() 
        self.logger = logging.getLogger(__name__)
        
    
    def get_user(self, username: str):
        user = self.db_session.query(UserIdentity).filter(UserIdentity.username == username, UserIdentity.activate_status.is_(True)).first() 

        return user
    
    def get_user_by_id(self, id: int):
        user = self.db_session.query(UserIdentity).filter(UserIdentity.id == id, UserIdentity.activate_status.is_(True)).first() 
        return user
    
    def get_hashed_password(self, password: str) -> str:
        return self.password_service.hash_password(password=password)
   
    
    def add_user(self, user: UserIdentity): 
        self.logger.info("Attempting to add user: %s", user.username)
        try:
            self.db_session.add(user)
            self.db_session.commit() 
            self.db_session.refresh(user)
        except IntegrityError as ex: 
            self.db_session.rollback() 
            self.logger.warning("Duplicate user creation attempt: %s", user.username, exc_info=ex)
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
        except SQLAlchemyError as ex: 
            self.db_session.rollback()
            self.logger.exception("Database error while creating user", exc_info=ex)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database operation failed")
        except Exception as ex:
            self.db_session.rollback() 
            self.logger.exception("Database error while creating user", exc_info=ex)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                                detail=f"Service failed to add {user.username}")
        return {"user_id": user.id, 
                "username": user.username, 
                "status": "SUCCESS",
                "message": f"{user.username} successfully added"}
    
    def update_user(self, user: UserIdentity, form_data: UserUpdate):

        user_exist = self.get_user(user.username)
        if user_exist:
            user_exist.first_name = form_data.first_name
            user_exist.last_name = form_data.last_name 
            user_exist.date_of_birth = form_data.date_of_birth 
            user_exist.password_hash = self.get_hashed_password(form_data.password)

            try: 
                self.db_session.commit() 
                return {
                    "id": user_exist.id, 
                    "user": user_exist.username, 
                    "message": "User successfully updated", 
                    "status": "Success"
                    }
            except Exception:
                self.db_session.rollback() 
                raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update")
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{user.username} doesn't exist")

    def get_all_users(self, page: int, limit: int):

        offset = (page - 1) * limit
        users = self.db_session.query(
            UserIdentity.id, 
            UserIdentity.username,
            UserIdentity.first_name, 
            UserIdentity.last_name, 
            UserIdentity.date_of_birth
            ).filter(UserIdentity.activate_status.is_(True)).offset(offset).limit(limit).all() 
        return users


    async def get_user_products(self, user_id: int):
        # Placeholder for actual implementation to fetch products associated with the user
        product_service_endpoint = f"{PRODUCT_SERVICE_BASE_URL}/products/"
        params = {"owner_user_id": user_id}

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(product_service_endpoint, params=params)
                
                if response.status_code == 404:
                    return MyProductResponse(
                        products=[],
                        total_products=0,
                        user_id=user_id
                    )
                
                if response.status_code != 200:
                    self.logger.error(f"Failed to fetch products for user_id {user_id}. Status code: {response.status_code}, Response: {response.text}")
                    raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Failed to fetch products from product service")
                
                response.raise_for_status() 
                product_data = response.json()

                products = [ProductRecord.model_validate(item) for item in product_data]

                if products: 
                    user_data = self.get_user_by_id(user_id)
                    if user_data:
                        return MyProductResponse(
                            products=products,
                            total_products=len(products),
                            user_id=user_id,
                            username=user_data.username,
                            first_name=user_data.first_name,
                            last_name=user_data.last_name,
                            date_of_birth=user_data.date_of_birth
                        )
                else: 
                    return MyProductResponse(
                        products=[],
                        total_products=0,
                        user_id=user_id
                    )
            
        except httpx.RequestError as ex:
            self.logger.error(f"Network error while fetching products for user_id {user_id}: {  ex}", exc_info=ex)
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Network error while fetching products")
        
        except httpx.HTTPStatusError as ex: 
            self.logger.error(f"HTTP error while fetching products for user_id {user_id}: {ex.response.status_code} - {ex.response.text}", exc_info=ex)
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Failed to fetch products from product service")
        
        except Exception as ex:
            self.logger.exception(f"Unexpected error while fetching products for user_id {user_id}", exc_info=ex)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="An unexpected error occurred while fetching products")       
        

            
    