from fastapi import FastAPI
from app.api.routes import product_routes

app = FastAPI(title="Product Service")

app.include_router(product_routes.router)

@app.get("/health")
def app_health(): 
    return {"status": "ok", "service": "products service"}