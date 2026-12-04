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
