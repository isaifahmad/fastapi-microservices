from fastapi import FastAPI, Depends
from app.api.routes import user_routes, auth_routes
from contextlib import asynccontextmanager
from sqlalchemy import text
from sqlalchemy.orm import Session 
from app.db.session import db_engine, get_db_session
from typing import Annotated
from app.core.logging_config import setup_logging
from app.core.redis_client import redis_manager

setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    with db_engine.connect() as con:
        con.execute(text("SELECT 1"))
    
    await redis_manager.connect_redis()

    try:
        yield 
    finally:
        await redis_manager.disconnect_redis() 

app = FastAPI(title="User Service", 
              lifespan=lifespan, 
              swagger_ui_parameters={"persistAuthorization": True})

app.include_router(auth_routes.router)
app.include_router(user_routes.router)


@app.get("/health")
def app_health(db_session: Annotated[Session, Depends(get_db_session)]):
    db_session.execute(text("SELECT 1"))
    return {"status": "ok", "service": "user_service"}
