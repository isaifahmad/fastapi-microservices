from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.db.models.category_model import Categories
import logging

class CategoryService:

    db_session: Session

    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.logger = logging.getLogger(__name__)

    def get_catory_by_name(self, category_name: str):
        category = self.db_session.query(Categories).filter_by(category_name=category_name).first()
        if not category:
            self.logger.warning(f"Category '{category_name}' not found.")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found.")
        self.logger.info(f"Category '{category_name}' retrieved successfully.")
        return category
    
    def check_category_exists_by_name(self, category_name: str) -> bool:
        category = self.db_session.query(Categories).filter_by(category_name=category_name).first()

        if category:
           return True
        else:
            return False
        
    def check_category_exists_by_id(self, category_id: int) -> bool:
        category = self.db_session.query(Categories).filter_by(id=category_id).first()

        if category:
           return True
        else:
            return False

    def add_category(self, category_name: str, owner_user_id: int):
        existing_category = self.check_category_exists_by_name(category_name)
        if existing_category:
            self.logger.warning(f"Category '{category_name}' already exists.")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category already exists.")
        
        new_category = Categories(category_name=category_name, owner_user_id=owner_user_id)
        try:
            self.db_session.add(new_category)
            self.db_session.commit()
            self.db_session.refresh(new_category)
            self.logger.info(f"Category '{category_name}' added successfully.")

            return new_category     
        
        except Exception as e:
            self.db_session.rollback()
            self.logger.error(f"Error adding category '{category_name}': {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error adding category.")
            