from app.routes.category import router as category_router
from app.routes.product import router as product_router
from app.routes.order import router as order_router
from app.routes.auth import router as auth_router

__all__ = ["category_router", "product_router", "order_router", "auth_router"]
