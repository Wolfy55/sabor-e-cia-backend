"""Schemas Pydantic para validação e resposta de categorias."""

from pydantic import BaseModel, ConfigDict

class CategoryCreate(BaseModel):
    """Define os dados necessários para cadastrar uma categoria."""

    name: str
    description: str | None = None

class CategoryUpdate(BaseModel):
    name: str | None = None
    description: str | None = None

class CategoryResponse(BaseModel):
    """Define os dados necessários para cadastrar uma categoria."""

    id: int
    name: str
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)