from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_current_owner
from app.db.database import get_db
from app.models.order import Order, OrderItem
from app.models.owner import OwnerAccount
from app.models.product import Product
from app.schemas.order import (
    OrderCreate,
    OrderItemResponse,
    OrderResponse,
    OrderStatusUpdate,
)

router = APIRouter(prefix="/pedidos", tags=["Orders"])
CENT = Decimal("0.01")


def serialize_order(order: Order) -> OrderResponse:
    return OrderResponse(
        numero=f"SC-{order.id:06d}",
        status=order.status,
        pagamento=order.payment_method,
        pagamento_status=order.payment_status,
        total=order.total,
        itens=[
            OrderItemResponse(
                produto=item.product_name,
                quantidade=item.quantity,
                preco_unitario=item.unit_price,
                subtotal=item.subtotal,
            )
            for item in order.items
        ],
        criado_em=order.created_at,
        mensagem="Pedido registrado para demonstração. Nenhuma cobrança real foi realizada.",
    )


def load_order(db: Session, order_id: int) -> Order:
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(data: OrderCreate, db: Session = Depends(get_db)):
    if data.entrega == "mesa" and not (data.mesa and data.mesa.strip()):
        raise HTTPException(status_code=422, detail="Informe o número da mesa.")

    quantities: dict[int, int] = {}
    for item in data.itens:
        quantities[item.id] = quantities.get(item.id, 0) + item.quantidade

    products = (
        db.query(Product)
        .filter(Product.id.in_(quantities.keys()))
        .all()
    )
    products_by_id = {product.id: product for product in products}

    if len(products_by_id) != len(quantities):
        raise HTTPException(status_code=404, detail="Um ou mais produtos do pedido não foram encontrados.")

    order_items: list[OrderItem] = []
    total = Decimal("0.00")
    for product_id, quantity in quantities.items():
        product = products_by_id[product_id]
        if not product.available:
            raise HTTPException(status_code=409, detail=f"O produto {product.name} está indisponível.")
        subtotal = (Decimal(product.price) * quantity).quantize(CENT)
        total += subtotal
        order_items.append(
            OrderItem(
                product_id=product.id,
                product_name=product.name,
                unit_price=product.price,
                quantity=quantity,
                subtotal=subtotal,
            )
        )

    total = total.quantize(CENT)
    if abs(total - data.total_exibido) > CENT:
        raise HTTPException(
            status_code=409,
            detail="O preço do cardápio foi atualizado. Atualize o carrinho e tente novamente.",
        )

    if data.pagamento == "dinheiro" and data.troco is not None and data.troco < total:
        raise HTTPException(status_code=422, detail="O valor informado para o troco é menor que o total.")
    if data.pagamento != "dinheiro" and data.troco is not None:
        raise HTTPException(status_code=422, detail="O campo troco só pode ser enviado para pagamento em dinheiro.")

    order = Order(
        customer_name=data.cliente.nome.strip(),
        customer_phone=data.cliente.telefone,
        fulfillment=data.entrega,
        table_number=data.mesa.strip() if data.entrega == "mesa" and data.mesa else None,
        payment_method=data.pagamento,
        change_for=data.troco if data.pagamento == "dinheiro" else None,
        notes=data.observacoes,
        total=total,
        status="recebido",
        payment_status="simulado",
        items=order_items,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return serialize_order(load_order(db, order.id))


@router.get("", response_model=list[OrderResponse])
def list_orders(
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    _owner: OwnerAccount = Depends(get_current_owner),
):
    query = db.query(Order).options(joinedload(Order.items))
    if status_filter:
        query = query.filter(Order.status == status_filter)
    orders = query.order_by(Order.created_at.desc(), Order.id.desc()).all()
    return [serialize_order(order) for order in orders]


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    _owner: OwnerAccount = Depends(get_current_owner),
):
    return serialize_order(load_order(db, order_id))


@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    data: OrderStatusUpdate,
    db: Session = Depends(get_db),
    _owner: OwnerAccount = Depends(get_current_owner),
):
    order = load_order(db, order_id)
    order.status = data.status
    db.commit()
    db.refresh(order)
    return serialize_order(load_order(db, order_id))
