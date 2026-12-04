# Backend — Sabor e Cia

API FastAPI com SQLAlchemy e SQLite.

## Execução (Windows PowerShell)

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Documentação: http://127.0.0.1:8000/docs

O banco SQLite é criado automaticamente como `sabor_e_cia.db`. No primeiro início, categorias e produtos de demonstração do cardápio são inseridos sem duplicação.

## Rotas principais

- Categorias: `/categories/`
- Produtos: `/products/`
- Pedidos: `/pedidos`

Pedidos guardam um retrato do nome e preço de cada produto no momento da compra. Pagamento é apenas demonstrativo, sem cobrança real.

## Contas dos proprietários

As alterações de categorias e produtos e as rotas administrativas de pedidos exigem autenticação. Não existe cadastro público de proprietários. Para criar uma conta individual, execute na pasta `backend`, com o ambiente virtual ativo:

```powershell
python -m pip install -r requirements.txt
python -m scripts.create_owner
```

O comando pede um nome de usuário e a senha sem mostrar a senha na tela. Execute-o uma vez para cada proprietário. O login da API é `POST /auth/login`; cada token expira em 30 minutos. Em produção, configure `JWT_SECRET_KEY` como variável de ambiente forte e exclusiva.
# Pagamento online com Mercado Pago

O checkout online usa o Checkout Pro. O servidor calcula os valores a partir do catálogo e só muda o status de pagamento após validar a assinatura da notificação e consultar o pagamento na API do Mercado Pago.

Para configurar em ambiente de teste:

1. Copie `.env.example` para `.env` dentro da pasta `backend`.
2. No painel de desenvolvedores do Mercado Pago, use as credenciais de teste e preencha `MP_ACCESS_TOKEN` e `MP_WEBHOOK_SECRET` no `.env`. Não envie esses valores por chat e não os coloque no frontend.
3. Configure `MP_WEBHOOK_URL` com uma URL HTTPS pública que aponte para `/pedidos/webhook/mercado-pago`. Em desenvolvimento local, será necessário publicar temporariamente o backend por um túnel HTTPS.
4. Mantenha `MP_ENVIRONMENT=sandbox` para usar o checkout de teste.
5. Reinicie a API para que ela leia as configurações do `.env`.

Sem essas configurações, pedidos em dinheiro continuam disponíveis e a opção de pagamento online informa que ainda não está configurada. Para pagamentos reais, o responsável pela cafeteria deve configurar as credenciais de produção e o endpoint HTTPS no painel do provedor.
