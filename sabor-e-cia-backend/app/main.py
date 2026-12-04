from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import prepare_database_schema
from app.models import Category, Order, OrderItem, OwnerAccount, Product  # noqa: F401
from app.routes import auth_router, category_router, order_router, product_router
from app.services.seed import initialize_catalog

prepare_database_schema()
initialize_catalog()

app = FastAPI(
    title="Sabor e Cia API",
    description="API do cardápio e dos pedidos da cafeteria Sabor e Cia",
    version="1.3.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(category_router)
app.include_router(product_router)
app.include_router(order_router)
app.include_router(auth_router)


@app.get("/", tags=["Status"])
def home():
    return {
        "message": "Sabor e Cia API online!",
        "documentation": "/docs",
        "version": app.version,
    }
