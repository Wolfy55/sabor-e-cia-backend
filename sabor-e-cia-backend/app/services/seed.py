from decimal import Decimal

from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.models.category import Category
from app.models.product import Product

CATALOG = {
    "Cafés": [
        ("Café expresso", "Café encorpado, servido na hora.", "6.00"),
        ("Cappuccino", "Café com leite vaporizado e espuma cremosa.", "10.00"),
    ],
    "Bolos": [
        ("Bolo de cenoura", "Fatia de bolo fofinho com cobertura de chocolate.", "9.00"),
    ],
    "Pães": [
        ("Pão de cebola", "Pão saborizado de cebola.", "18.00"),
    ],
    "Tortas e sobremesas": [
        ("Torta de Pistache", "Torta cremosa de pistache, com massa crocante e recheio macio.", "18.00"),
        ("Torta de Limão", "Torta de limão com massa crocante e recheio cremoso, na medida certa.", "18.00"),
    ],
    "Salgados": [
        ("Coxinha", "Salgado de frango com massa macia, frito na hora.", "7.00"),
    ],
}


def seed_catalog(db: Session) -> None:
    categories: dict[str, Category] = {}
    for name in CATALOG:
        category = db.query(Category).filter(Category.name == name).first()
        if category is None:
            category = Category(name=name, description=f"Produtos da categoria {name}.")
            db.add(category)
            db.flush()
        categories[name] = category

    for category_name, products in CATALOG.items():
        category = categories[category_name]
        for name, description, price in products:
            exists = db.query(Product).filter(Product.name == name).first()
            if exists is None:
                db.add(
                    Product(
                        name=name,
                        description=description,
                        price=Decimal(price),
                        image=None,
                        available=True,
                        category_id=category.id,
                    )
                )
    db.commit()


def initialize_catalog() -> None:
    db = SessionLocal()
    try:
        seed_catalog(db)
    finally:
        db.close()
