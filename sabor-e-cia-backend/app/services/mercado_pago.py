import hashlib
import hmac
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from fastapi import HTTPException

API_BASE = "https://api.mercadopago.com"


def _request_json(url: str, token: str, method: str, body: dict | None = None) -> dict:
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    payload = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        payload = json.dumps(body).encode("utf-8")
    request = Request(url, data=payload, headers=headers, method=method)
    with urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def _configuration() -> tuple[str, str, str, str]:
    token = os.getenv("MP_ACCESS_TOKEN", "").strip()
    webhook_secret = os.getenv("MP_WEBHOOK_SECRET", "").strip()
    webhook_url = os.getenv("MP_WEBHOOK_URL", "").strip()
    frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173").strip().rstrip("/")
    environment = os.getenv("MP_ENVIRONMENT", "sandbox").strip().lower()
    if not token or not webhook_secret or not webhook_url:
        raise HTTPException(
            status_code=503,
            detail="Pagamento online ainda não configurado. Escolha dinheiro ou fale com a cafeteria.",
        )
    if not webhook_url.startswith("https://"):
        raise HTTPException(status_code=503, detail="Configure uma URL HTTPS pública para as notificações de pagamento.")
    if environment not in {"sandbox", "production"}:
        raise HTTPException(status_code=503, detail="MP_ENVIRONMENT deve ser sandbox ou production.")
    if environment == "production" and not frontend_url.startswith("https://"):
        raise HTTPException(status_code=503, detail="Pagamentos reais exigem uma URL HTTPS para o frontend.")
    return token, webhook_url, frontend_url, environment


def create_preference(order, webhook_url: str, frontend_url: str, environment: str) -> str:
    token = os.getenv("MP_ACCESS_TOKEN", "").strip()
    if not token:
        raise HTTPException(status_code=503, detail="Pagamento online não configurado.")

    preference = {
        "items": [
            {
                "id": str(item.product_id or item.product_name),
                "title": item.product_name,
                "quantity": item.quantity,
                "currency_id": "BRL",
                "unit_price": float(item.unit_price),
            }
            for item in order.items
        ],
        "external_reference": str(order.id),
        "back_urls": {
            "success": f"{frontend_url}/?pagamento=retorno",
            "pending": f"{frontend_url}/?pagamento=retorno",
            "failure": f"{frontend_url}/?pagamento=retorno",
        },
        "notification_url": webhook_url,
        "auto_return": "approved",
        "statement_descriptor": "SABOR E CIA",
    }
    try:
        data = _request_json(f"{API_BASE}/checkout/preferences", token, "POST", preference)
        checkout_url = data.get("sandbox_init_point") if environment == "sandbox" else data.get("init_point")
        if not checkout_url:
            raise ValueError("O Mercado Pago não retornou o link de checkout.")
        return checkout_url
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Não foi possível iniciar o checkout do Mercado Pago. Tente novamente.") from exc


def verify_webhook_signature(signature: str | None, request_id: str | None, payment_id: str | None) -> bool:
    secret = os.getenv("MP_WEBHOOK_SECRET", "").strip()
    if not secret or not signature or not request_id or not payment_id or not payment_id.isdigit():
        return False

    parts = {}
    for part in signature.split(","):
        key, separator, value = part.strip().partition("=")
        if separator:
            parts[key] = value
    timestamp, received_hash = parts.get("ts"), parts.get("v1")
    if not timestamp or not received_hash:
        return False

    manifest = f"id:{payment_id.lower()};request-id:{request_id};ts:{timestamp};"
    expected_hash = hmac.new(secret.encode(), manifest.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_hash, received_hash)


def get_payment(payment_id: str) -> dict:
    token = os.getenv("MP_ACCESS_TOKEN", "").strip()
    if not token:
        raise HTTPException(status_code=503, detail="Pagamento online não configurado.")
    try:
        return _request_json(f"{API_BASE}/v1/payments/{payment_id}", token, "GET")
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Não foi possível consultar o pagamento no Mercado Pago.") from exc


def require_payment_configuration() -> tuple[str, str, str, str]:
    return _configuration()
