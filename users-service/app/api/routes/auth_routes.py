from fastapi import APIRouter, Depends, HTTPException, status
from typing import Annotated
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from app.db.session import get_db_session
from app.services.auth_token_service import AuthTokenService 
from app.schemas.auth_schema import AuthToken, AuthTokenData



router = APIRouter(prefix="/auth", tags=["auth"])

def get_auth_token_service(db_session: Annotated[Session, Depends(get_db_session)]) -> AuthTokenService:
    return AuthTokenService(db_session)

@router.post("/token", response_model=AuthToken)
async def auth_user(form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
                    auth_token_service: Annotated[AuthTokenService, Depends(get_auth_token_service)]
                    ): 
    if auth_token_service.check_user_auth(username=form_data.username, password=form_data.password):
        current_user = auth_token_service.get_cuurent_user()
        access_token = auth_token_service.create_access_token(user_id=current_user.id, username=current_user.username, token_type="access")

        return AuthToken(access_token=access_token, token_type="bearer")
    else: 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                            detail="Username/Password don't match",
                            headers={"WWW-Authenticate": "Bearer"}
                            )


