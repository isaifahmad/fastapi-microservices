from fastapi import FastAPI
from app.api.routes import product_routes, category_route
from contextlib import asynccontextmanager
from app.core.logging_config import setup_logging
from app.core.redis_client import redis_manager

setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await redis_manager.connect_redis()
    yield
    await redis_manager.disconnect_redis() 


app = FastAPI(title="Product Service", lifespan=lifespan)

app.include_router(product_routes.router)
app.include_router(category_route.router)

@app.get("/health")
def app_health(): 
    return {"status": "ok", "service": "products service"}