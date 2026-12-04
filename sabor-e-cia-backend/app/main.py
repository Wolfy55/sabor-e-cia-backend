import os
from pathlib import Path


def load_local_environment() -> None:
    """Carrega as configurações do arquivo .env sem dependências extras."""
    env_file = Path(__file__).resolve().parents[1] / ".env"
    try:
        lines = env_file.read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        return

    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        if key and key not in os.environ:
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]
            os.environ[key] = value


load_local_environment()


def configured_cors_origins() -> list[str]:
    origins = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    return [origin.strip().rstrip("/") for origin in origins.split(",") if origin.strip()]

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
        *configured_cors_origins(),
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
