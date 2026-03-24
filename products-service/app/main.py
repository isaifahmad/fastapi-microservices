from fastapi import FastAPI
from app.api.routes import product_routes, category_route

app = FastAPI(title="Product Service")

app.include_router(product_routes.router)
app.include_router(category_route.router)

@app.get("/health")
def app_health(): 
    return {"status": "ok", "service": "products service"}