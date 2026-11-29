"""Schemas Pydantic para validação e resposta de produtos."""

from decimal import Decimal
from pydantic import BaseModel, ConfigDict

class ProductCreate(BaseModel):
    """Define os dados necessários para cadastrar um produto."""

    name: str
    description: str | None = None
    price: Decimal
    image: str | None = None
    available: bool = True
    category_id: int