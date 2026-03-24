from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.db.models.product_model import Products  
from app.services.category_service import CategoryService 
import logging
from app.db.models.category_model import Categories

class ProductService:

    db_session: Session
    category_service: CategoryService

    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.logger = logging.getLogger(__name__)
        self.category_service = CategoryService(db_session)

    
    def check_product_code_exists(self, product_code: str) -> bool:
        product = self.db_session.query(Products).filter_by(product_code=product_code).first()

        if product:
           return True
        else:
            return False
        
    def check_product_exist_in_category(self, 
                                        category_id: int, 
                                        product_name: str) -> bool:
        product = self.db_session.query(Products).filter_by(category_id=category_id, product_name=product_name).first()

        if product:
           return True
        else:
            return False
        
    def valid_product_dates(self, product_release_date, product_expiry_date) -> bool:
        if product_release_date and product_expiry_date:
            if product_release_date >= product_expiry_date:
                return False
        return True
    
    def valid_category(self, category_id: int) -> bool:
        return self.category_service.check_category_exists_by_id(category_id)
    
    def add_product(self,
                    product_name: str,
                    category_id: int,
                    price: float,
                    product_code: str,
                    brand: str,
                    product_release_date,
                    product_expiry_date,
                    product_version: str,
                    product_description: str,
                    owner_user_id: int,
                    company_id: int):
        
        if not self.valid_category(category_id):
            self.logger.warning(f"Category with ID '{category_id}' does not exist.")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid category ID.")
        
        if self.check_product_code_exists(product_code):
            self.logger.warning(f"Product code '{product_code}' already exists.")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product code already exists.")
        
        if self.check_product_exist_in_category(category_id, product_name):
            self.logger.warning(f"Product '{product_name}' already exists in category ID '{category_id}'.")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product already exists in the specified category.")
        
        if not self.valid_product_dates(product_release_date, product_expiry_date):
            self.logger.warning("Invalid product release and expiry dates.")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product release date must be before expiry date.")
        
        new_product = Products(
            product_name=product_name,
            category_id=category_id,
            price=price,
            product_code=product_code,
            brand=brand,
            product_release_date=product_release_date,
            product_expiry_date=product_expiry_date,
            product_version=product_version,
            product_description=product_description,
            owner_user_id=owner_user_id,
            company_id=company_id
        )
        
        try:
            self.db_session.add(new_product)
            self.db_session.commit()
            self.db_session.refresh(new_product)
            self.logger.info(f"Product '{product_name}' added successfully.")

            return new_product     
        
        except Exception as e:
            self.db_session.rollback()
            self.logger.error(f"Error adding product '{product_name}': {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error adding product.")
    
    def get_all_products(self, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit

        rows = (self.db_session.query(Products, Categories.category_name)).outerjoin(Categories, Products.category_id == Categories.id).offset(offset).limit(limit).all()

        products = []

        for product, category_name in rows:
            product_data = {
                "id": product.id,
                "product_name": product.product_name,
                "owner_user_id": product.owner_user_id,
                "category_id": product.category_id,
                "category_name": category_name,
                "price": product.price,
                "product_code": product.product_code,
                "brand": product.brand,
                "product_release_date": product.product_release_date,
                "product_expiry_date": product.product_expiry_date,
                "product_version": product.product_version,
                "product_description": product.product_description,
                "is_active": product.is_active,
                "is_available": product.is_available,
                "created_at": product.created_at,
                "updated_at": product.updated_at
            }
            products.append(product_data)
        return products    

    def get_products_by_owner(self, owner_user_id: int, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit

        rows = (self.db_session.query(Products, Categories.category_name)).filter_by(owner_user_id=owner_user_id).outerjoin(Categories, Products.category_id == Categories.id).offset(offset).limit(limit).all()

        products = []

        for product, category_name in rows:
            product_data = {
                "id": product.id,
                "product_name": product.product_name,
                "owner_user_id": product.owner_user_id,
                "category_id": product.category_id,
                "category_name": category_name,
                "price": product.price,
                "product_code": product.product_code,
                "brand": product.brand,
                "product_release_date": product.product_release_date,
                "product_expiry_date": product.product_expiry_date,
                "product_version": product.product_version,
                "product_description": product.product_description,
                "is_active": product.is_active,
                "is_available": product.is_available,
                "created_at": product.created_at,
                "updated_at": product.updated_at
            }
            products.append(product_data)
        return products    


        