from sqlalchemy.orm import Session
from app.db.models.user_model import UserIdentity, UserPreferences
from app.schemas.user_schema import UserCreate, UserPreferenceCreate
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.services.user_service import UserService
import logging
from app.core.redis_client import get_redis_client
from app.core.config import settings 
import json

class UserPreferenceService(UserService):

    def __init__(self, db_session: Session):
        super().__init__(db_session)
        self.logger = logging.getLogger(__name__)

    async def get_user_preferences(self, user_id: int):
        user = self.get_user_by_id(id=user_id)

        if not user:
            self.logger.warning("User not found for retrieving preferences: %d", user_id)
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        redis_client = get_redis_client()

        cache_key = f"user_preferences:{user_id}"

        cached_data = await redis_client.get(cache_key)

        if cached_data:
            self.logger.info("Cache[{cache_key}] hit for user preferences: %d", user_id)
            return json.loads(cached_data)


        prefs = self.db_session.query(UserPreferences).filter(UserPreferences.user_id == user_id).first()

        if not prefs:
            self.logger.info("No preferences found for user in DB: %d", user_id)
            return {}
        else:

            pref_dict = {
                            "user_id": user_id,
                            "email_enabled": prefs.email_enabled,
                            "sms_enabled": prefs.sms_enabled,
                            "whatsapp_enabled": prefs.whatsapp_enabled,
                            "in_app_enabled": prefs.in_app_enabled
                        }

            await redis_client.set(cache_key,
                                   json.dumps(pref_dict),
                                   ex=settings.USER_CACHE_TTL_SECONDS
                                   )
            self.logger.info("Cache[{cache_key}] miss for user preferences: %d. Caching result.", user_id)

            return pref_dict

    def set_user_preferences(self, user_id: int, preferences: UserPreferenceCreate):
        user = self.get_user_by_id(id=user_id)

        if not user:
            self.logger.warning("User not found for setting preferences: %d", user_id)
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user_prefs = UserPreferences(user_id=user_id,
                                     email_enabled=preferences.email_enabled,
                                     sms_enabled=preferences.sms_enabled,
                                     whatsapp_enabled=preferences.whatsapp_enabled,
                                     in_app_enabled=preferences.in_app_enabled)
        
        user_prefs_existing = self.get_user_preferences(user_id=user_id)

        if user_prefs_existing:
            try:
                self.db_session.query(UserPreferences).filter(UserPreferences.user_id == user_id).update({
                    "email_enabled": preferences.email_enabled,
                    "sms_enabled": preferences.sms_enabled,
                    "whatsapp_enabled": preferences.whatsapp_enabled,
                    "in_app_enabled": preferences.in_app_enabled
                })
                self.db_session.commit()
            except SQLAlchemyError as ex:
                self.db_session.rollback()
                self.logger.exception("Database error while updating preferences for user: %d", user_id, exc_info=ex)
                raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database operation failed")
            except Exception as ex:
                self.db_session.rollback()
                self.logger.exception("Error while updating preferences for user: %d", user_id, exc_info=ex)
                raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update preferences")
        else:

            try:
                self.db_session.add(user_prefs)
                self.db_session.commit()
                self.db_session.refresh(user_prefs)
            except IntegrityError as ex:
                self.db_session.rollback()
                self.logger.warning("Duplicate preference setting attempt for user: %d", user_id, exc_info=ex)
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Preferences already set for this user")
            except SQLAlchemyError as ex:
                self.db_session.rollback()
                self.logger.exception("Database error while setting preferences for user: %d", user_id, exc_info=ex)
                raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database operation failed")
            except Exception as ex:
                self.db_session.rollback()
                self.logger.exception("Error while setting preferences for user: %d", user_id, exc_info=ex)
                raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to set preferences")
        
        return {"user_id": user_id, "status": "Preferences set successfully"}