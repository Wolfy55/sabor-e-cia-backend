from fastapi import FastAPI
from app.db.database import engine, Base
from app.models import Category, Product
from app.routes.category import router as category_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sabor e cia API",
    description="API do sistema de pedidos da cafeteria Sabor e Cia",
    version="1.2.0"
)

app.include_router(category_router)

@app.get("/", tags=["Status"])
def home():
    return{
        "message": "Sabor e cia API online!",
        "doc": "/docs"
    }