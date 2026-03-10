from fastapi import FastAPI
from app.api.routes import user_routes, auth_routes

app = FastAPI(title="User Service")

app.include_router(user_routes.router)
app.include_router(auth_routes.router)

@app.get("/health")
def app_health():
    return {"status": "ok", "service": "user_service"}
