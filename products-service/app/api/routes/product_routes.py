from fastapi import APIRouter

router = APIRouter(prefix="/products", tags=["products"])

@router.get("/list")
def list_products():
    return {"status": "ok", "message": "List of products"} 

