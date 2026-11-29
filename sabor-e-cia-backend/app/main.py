from fastapi import FastAPI
from app.db.database import engine, Base
from app.models import Category, Product

app = FastAPI(
    title="Sabor e cia API",
    description="API do sistema de pedidos da cafeteria Sabor e Cia",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

@app.get("/", tags=["Status"])
def home():
    return{
        "message": "Sabor e cia API online!",
        "doc": "/docs"
    }