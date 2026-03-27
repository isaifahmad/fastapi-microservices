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

PRODUCT_SERVICE_BASE_URL = "http://localhost:8002"

class Settings(BaseSettings):
    APP_NAME: str
    REDIS_URL: str
    USER_CACHE_TTL_SECONDS: int

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()