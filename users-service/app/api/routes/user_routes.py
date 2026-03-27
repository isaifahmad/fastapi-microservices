from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas.user_schema import UserCreate, UserPreferenceCreate, UserUpdate, UserList
from app.db.models.user_model import UserIdentity
from app.services.user_pref_service import UserPreferenceService
from app.services.user_service import UserService
from app.services.auth_token_service import AuthTokenService, oauth2_scheme
from typing import Annotated
from sqlalchemy.orm import Session 
from app.db.session import get_db_session
from app.schemas.auth_schema import AuthToken, AuthTokenData
from fastapi.security import OAuth2PasswordBearer 
import logging


router = APIRouter(prefix="/users", tags=["users"])
logger = logging.getLogger(__name__)

#Dependency injection for securing Database session 
def get_user_service(db_session: Annotated[Session, Depends(get_db_session)]) -> UserService:
    return UserService(db_session)

def get_user_preferences_service(db_session: Annotated[Session, Depends(get_db_session)]) -> UserPreferenceService:
    return UserPreferenceService(db_session)

def get_auth_service(db_session: Annotated[Session, Depends(get_db_session)]): 
    return AuthTokenService(db_session)

def check_user_authenticated(token: Annotated[str, Depends(oauth2_scheme)],
                             auth_token_service: Annotated[AuthTokenService, Depends(get_auth_service)]): 
    return auth_token_service.get_user_with_valid_access_token(token=token)

#Defining endpoints and respective routes 
@router.post("/add", status_code=status.HTTP_201_CREATED)
def create_user(user_request: UserCreate, 
                user_service: Annotated[UserService, Depends(get_user_service)]):
    
    user_obj = user_service.get_user(username=user_request.username) 

    if user_obj:
        logger.warning("Duplicate user creation attempt: %s", user_request.username, exc_info=True) 
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, 
                            detail=f"FAILED! {user_request.username} already exists"
        )
    user_record = UserIdentity(username=user_request.username,
                               first_name=user_request.first_name,
                               last_name=user_request.last_name,
                               date_of_birth=user_request.date_of_birth,
                               password_hash=user_service.get_hashed_password(user_request.password))
    return user_service.add_user(user_record)

@router.post("/update", status_code=status.HTTP_201_CREATED)
def update_user(user_request: UserUpdate, 
                logged_in_user: Annotated[UserIdentity, Depends(check_user_authenticated)], 
                user_service: Annotated[UserService, Depends(get_user_service)]):
    return user_service.update_user(user=logged_in_user, form_data=user_request)

@router.get("/list", response_model=list[UserList])
def get_all_users(logged_in_user: Annotated[UserIdentity, Depends(check_user_authenticated)], 
                  user_service: Annotated[UserService, Depends(get_user_service)],
                  page: int = 1, limit: int = 10):
    return user_service.get_all_users(page=page, limit=limit)

@router.get("/me", response_model=UserList)
def get_current_user(logged_in_user: Annotated[UserIdentity, Depends(check_user_authenticated)]):
    return logged_in_user

@router.get("/my-products")
async def get_my_products(user_service: Annotated[UserService, Depends(get_user_service)],
                    logged_in_user: Annotated[UserIdentity, Depends(check_user_authenticated)]):

    return await user_service.get_user_products(user_id=logged_in_user.id)

@router.post("/preferences/set")
def set_preferences(preferences: UserPreferenceCreate,
                    user_preferences_service: Annotated[UserPreferenceService, Depends(get_user_preferences_service)],
                    logged_in_user: Annotated[UserIdentity, Depends(check_user_authenticated)]):
    return user_preferences_service.set_user_preferences(user_id=logged_in_user.id, preferences=preferences)

@router.get("/preferences/get")
async def get_preferences(user_preferences_service: Annotated[UserPreferenceService, Depends(get_user_preferences_service)],
                    logged_in_user: Annotated[UserIdentity, Depends(check_user_authenticated)]):
    return await user_preferences_service.get_user_preferences(user_id=logged_in_user.id)