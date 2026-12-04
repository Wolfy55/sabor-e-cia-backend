from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_current_owner
from app.db.database import get_db
from app.models.order import OrderItem
from app.models.owner import OwnerAccount
from app.models.product import Product
from app.models.category import Category
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])


def serialize_product(product: Product) -> dict:
    return {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "price": product.price,
        "image": product.image,
        "available": product.available,
        "category_id": product.category_id,
        "category_name": product.category.name,
    }


def get_category_or_404(db: Session, category_id: int) -> Category:
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db),
    _owner: OwnerAccount = Depends(get_current_owner),
):
    get_category_or_404(db, data.category_id)
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return serialize_product(product)


@router.get("/", response_model=list[ProductResponse])
def list_products(
    available: bool | None = Query(default=None),
    category_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    query = db.query(Product).options(joinedload(Product.category))
    if available is not None:
        query = query.filter(Product.available == available)
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    return [serialize_product(product) for product in query.order_by(Product.name).all()]


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = (
        db.query(Product)
        .options(joinedload(Product.category))
        .filter(Product.id == product_id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return serialize_product(product)


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    data: ProductUpdate,
    db: Session = Depends(get_db),
    _owner: OwnerAccount = Depends(get_current_owner),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    changes = data.model_dump(exclude_unset=True)
    if "category_id" in changes and changes["category_id"] is not None:
        get_category_or_404(db, changes["category_id"])
    for field, value in changes.items():
        if value is not None or field in {"description", "image"}:
            setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return serialize_product(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    _owner: OwnerAccount = Depends(get_current_owner),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    used_in_orders = db.query(OrderItem).filter(OrderItem.product_id == product_id).first()
    if used_in_orders:
        raise HTTPException(
            status_code=409,
            detail="This product belongs to an order and cannot be deleted. Mark it as unavailable instead.",
        )

    db.delete(product)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
