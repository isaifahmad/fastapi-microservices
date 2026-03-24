from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session 
from datetime import datetime, timedelta, timezone
from fastapi.security import OAuth2PasswordBearer 
from typing import Annotated
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
from app.services.user_service import UserService
from app.services.password_service import PasswordService
from app.db.models.user_model import UserIdentity
from app.core.config import SECRET_KEY, ALGO

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

class AuthTokenService: 
    db_session: Session 
    ACCESS_TOKEN_EXPIRY_MINUTES: int 
    REFRESH_TOKEN_EXPIRY_MINUTES: int 
    credential_exception: HTTPException
    token_exception: HTTPException 
    user_service: UserService
    password_service: PasswordService
    current_user: UserIdentity | None

    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.user_service = UserService(db_session) 
        self.ACCESS_TOKEN_EXPIRY_MINUTES = 10 
        self.REFRESH_TOKEN_EXPIRY_MINUTES = (7*24*60)
        
        self.credential_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                                                  detail="Authentication failed. Invalid username or password",
                                                  headers={"WWW-Authenticate": "Bearer"}
                                                  )
        
        self.token_exception = HTTPException(status_code=status.HTTP_403_FORBIDDEN, 
                                             detail="Access expired. Authenticate again",
                                             headers={"WWW-Authenticate": "Bearer"}
                                             )
        
        self.token_exception1 = HTTPException(status_code=status.HTTP_403_FORBIDDEN, 
                                             detail="Access expired. Authenticate again1",
                                             headers={"WWW-Authenticate": "Bearer"}
                                             )
        self.token_exception2 = HTTPException(status_code=status.HTTP_403_FORBIDDEN, 
                                             detail="Access expired. Authenticate again2",
                                             headers={"WWW-Authenticate": "Bearer"}
                                             )
        self.password_service = PasswordService() 

    #Function to create a new ACCESS TOKEN 
    def create_access_token(self, user_id:int, username: str, token_type: str):

        if user_id is None or username is None or token_type is None:
            raise ValueError("User ID, Username, and Token type are required for token payload")

        expires_delta = self.ACCESS_TOKEN_EXPIRY_MINUTES
     
        if token_type == 'refresh':
            expires_delta = self.REFRESH_TOKEN_EXPIRY_MINUTES

        expire = datetime.now(timezone.utc) + timedelta(minutes=expires_delta)
        
        to_encode = {
            "sub": username,
            "userid": user_id, 
            "token_type": token_type
            }
        
        to_encode.update({"exp": expire})

        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGO)
        return encoded_jwt
    #End of function 
    
    #Function to return user object if access token is valid to check valid authentication 
    def get_user_with_valid_access_token(self, token: str):

        try:
            payload = jwt.decode(token, 
                                    SECRET_KEY, 
                                    algorithms=[ALGO],
                                    options={"require":["sub", "userid", "exp", "token_type"]}
                                    )
            
            username = payload.get('sub')
            token_type = payload.get('token_type')

            if username is None:
                raise self.credential_exception
            
            if token_type is None or token_type != "access": 
                raise self.token_exception
        except ExpiredSignatureError:
            raise self.token_exception1
        except InvalidTokenError:
            raise self.token_exception2
        
        #calling get_user() from user_service to get user object againt the username 
        user = self.user_service.get_user(username) 

        if user is None:
            raise self.credential_exception
        
        return user


    def check_user_auth(self, username: str, password: str) -> bool: 
        user_record = self.user_service.get_user(username=username)

        if not user_record:
            return False
        else:
            self.current_user = user_record
        
        return self.password_service.verify_password(password, user_record.password_hash)
    
    def get_cuurent_user(self):
        return self.current_user
        
