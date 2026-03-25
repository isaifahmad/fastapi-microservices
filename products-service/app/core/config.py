import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv() 

def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value

DB_HOST = require_env("DATABASE_HOST")
DB_PORT = require_env("DATABASE_PORT")
DB_NAME = require_env("DATABASE_NAME")
DB_USER = require_env("DATABASE_USER")
DB_PASSWORD = require_env("DATABASE_PASSWORD")
SECRET_KEY = require_env("SECRET_KEY")
ALGO = require_env("ALGO")

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

class Settings(BaseSettings):
    APP_NAME: str 
    REDIS_URL: str
    PRODUCT_CACHE_TTL_SECONDS: int

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

                                         