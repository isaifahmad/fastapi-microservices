from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.db.models.product_model import Products  
from app.services.category_service import CategoryService 
import logging
from app.db.models.category_model import Categories
import json
from app.core.redis_client import get_redis_client
from app.core.config import settings

class ProductService:

    db_session: Session
    category_service: CategoryService

    #Constructor to initiate the class
    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.logger = logging.getLogger(__name__)
        self.category_service = CategoryService(db_session)

    # Function to check a product_code is already existing in database
    # Returns True if existing else False    
    def check_product_code_exists(self, product_code: str) -> bool:
        product = self.db_session.query(Products).filter_by(product_code=product_code).first()

        if product:
           return True
        else:
            return False
    
    # Function to check a category_id and product_name as a composite key are already existing in database
    # Returns True if existing else False 
    def check_product_exist_in_category(self, 
                                        category_id: int, 
                                        product_name: str) -> bool:
        product = self.db_session.query(Products).filter_by(category_id=category_id, product_name=product_name).first()

        if product:
           return True
        else:
            return False
    
    # Function to check a product release date and expiry date 
    # Returns True if Expiry date is greater than Release date of the product
    def valid_product_dates(self, product_release_date, product_expiry_date) -> bool:
        if product_release_date and product_expiry_date:
            if product_release_date >= product_expiry_date:
                return False
        return True
    
    #Function to check if category already exists or not for adding the product
    # Returns True if category exists else False
    def valid_category(self, category_id: int) -> bool:
        return self.category_service.check_category_exists_by_id(category_id)
    
    #Function to add a new product to the database with all the necessary validations and error handling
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
    
    #Function to get all products with pagination and caching in Redis 
    # Returns a list of products with category name and other details
    # It first checks the Redis cache for the data, if not found then queries the database, stores the result in Redis and returns the data
    async def get_all_products(self, page: int = 1, limit: int = 10):

        redis_client = get_redis_client()
        

        offset = (page - 1) * limit

        cache_key = f"all_products:Page:{page}:Limit:{limit}"

        cached_data = await redis_client.get(cache_key)

        if cached_data:
            self.logger.info(f"Returning all products from Redis cache with key:{cache_key}")
            return json.loads(cached_data)

        rows = (self.db_session.query(Products, Categories.category_name)).outerjoin(Categories, Products.category_id == Categories.id).offset(offset).limit(limit).all()

        products = []

        for product, category_name in rows:
            product_data = {
                "id": product.id,
                "product_name": product.product_name,
                "owner_user_id": product.owner_user_id,
                "category_id": product.category_id,
                "category_name": category_name,
                "price": float(product.price) if product.price is not None else None,
                "product_code": product.product_code,
                "brand": product.brand,
                "product_release_date": str(product.product_release_date) if product.product_release_date else None,
                "product_expiry_date": str(product.product_expiry_date) if product.product_expiry_date else None,
                "product_version": product.product_version,
                "product_description": product.product_description,
                "is_active": product.is_active,
                "is_available": product.is_available,
                "created_at": product.created_at.isoformat() if product.created_at else None,
                "updated_at": product.updated_at.isoformat() if product.updated_at else None    
            }
            products.append(product_data)

            #Adding product data to Redis cache with an expiration time (e.g., 5 minutes)
            await redis_client.set(
                cache_key, 
                json.dumps(products),
                ex=settings.PRODUCT_CACHE_TTL_SECONDS
            )
            self.logger.info(f"Setting all products in Redis cache with key:{cache_key} with TTL of {settings.PRODUCT_CACHE_TTL_SECONDS}")

        return products    

    # Function to get products by owner_user_id with pagination and caching in Redis
    # Returns a list of products for the specified owner_user_id with category name and other details
    # It first checks the Redis cache for the data, if not found then queries the database, stores the result in Redis and returns the data
    async def get_products_by_owner(self, owner_user_id: int, page: int = 1, limit: int = 10):
        redis_client = get_redis_client()

        offset = (page - 1) * limit
        cache_key = f"Products:Owner:{owner_user_id}:Page:{page}:Limit:{limit}"

        # Get data from Redis cache first 
        cached_data = await redis_client.get(cache_key)


        if cached_data:
            self.logger.info(f"Returning cached products for owner_user_id {owner_user_id}: {cache_key}")
            return json.loads(cached_data)

        self.logger.info(f"Cache miss for key={cache_key}, querying DB")
        rows = (self.db_session.query(Products, Categories.category_name)).filter_by(owner_user_id=owner_user_id).outerjoin(Categories, Products.category_id == Categories.id).offset(offset).limit(limit).all()

        products = []

        for product, category_name in rows:
            product_data = {
                "id": product.id,
                "product_name": product.product_name,
                "owner_user_id": product.owner_user_id,
                "category_id": product.category_id,
                "category_name": category_name,
                "price": float(product.price) if product.price is not None else None,
                "product_code": product.product_code,
                "brand": product.brand,
                "product_release_date": str(product.product_release_date) if product.product_release_date else None,
                "product_expiry_date": str(product.product_expiry_date) if product.product_expiry_date else None,
                "product_version": product.product_version,
                "product_description": product.product_description,
                "is_active": product.is_active,
                "is_available": product.is_available,
                "created_at": product.created_at.isoformat() if product.created_at else None,
                "updated_at": product.updated_at.isoformat() if product.updated_at else None    
            }
            products.append(product_data)


        # Cache the data in Redis with an expiration time (e.g., 5 minutes)
        await redis_client.set(
            cache_key, 
            json.dumps(products),
            ex=settings.PRODUCT_CACHE_TTL_SECONDS
        )

        self.logger.info(f"Cached products for owner_user_id {owner_user_id}: {cache_key} with TTL {settings.PRODUCT_CACHE_TTL_SECONDS} seconds")

        return products    

    #Function to clear Redis cache for a specific owner_user_id when a new product is added or existing product is updated or deleted for that owner_user_id
    async def clear_cache_for_product_owner(self, owner_user_id: int):
        redis_client = get_redis_client()
        pattern = f"products:owner:{owner_user_id}:*"
      

        async for key in redis_client.scan_iter(match=pattern):
            await redis_client.delete(key)

        self.logger.info(f"Cleared Redis cache for owner_user_id {owner_user_id} with pattern {pattern}")

        