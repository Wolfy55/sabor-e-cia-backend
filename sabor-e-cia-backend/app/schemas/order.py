from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class CustomerData(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    telefone: str = Field(min_length=10, max_length=20)


class OrderItemCreate(BaseModel):
    id: int = Field(gt=0)
    quantidade: int = Field(gt=0, le=50)


class OrderCreate(BaseModel):
    cliente: CustomerData
    entrega: Literal["mesa", "balcao"]
    mesa: str | None = Field(default=None, max_length=20)
    pagamento: Literal["mercado_pago", "dinheiro"]
    troco: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    observacoes: str | None = Field(default=None, max_length=1000)
    itens: list[OrderItemCreate] = Field(min_length=1)
    total_exibido: Decimal = Field(gt=0, max_digits=10, decimal_places=2)


class OrderItemResponse(BaseModel):
    produto: str
    quantidade: int
    preco_unitario: Decimal
    subtotal: Decimal


class OrderResponse(BaseModel):
    numero: str
    status: str
    pagamento: str
    pagamento_status: str
    total: Decimal
    itens: list[OrderItemResponse]
    criado_em: datetime
    mensagem: str
    checkout_url: str | None = None


class OrderStatusUpdate(BaseModel):
    status: Literal["recebido", "em_preparo", "pronto", "finalizado", "cancelado"]
