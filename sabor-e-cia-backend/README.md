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
## Publicação: Neon + Render + Vercel

O Neon fornece o PostgreSQL. Para executar esta API FastAPI, publique o backend como um Web Service (por exemplo, no Render) e configure o projeto Vercel para chamar a URL pública da API.

### Backend no Render

Crie um Web Service conectado ao repositório do backend e configure:

- Root Directory: `sabor-e-cia-backend`
- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

Configure as variáveis de ambiente no painel do serviço:

- `DATABASE_URL`: URL PostgreSQL copiada do botão **Connect** no Neon. Mantenha `sslmode=require`; a URL pooled (host com `-pooler`) é adequada para a API.
- `APP_ENV`: `production`
- `JWT_SECRET_KEY`: valor aleatório forte, exclusivo deste ambiente.
- `CORS_ORIGINS`: origem exata do site publicado, por exemplo `https://seu-site.vercel.app` (sem barra final). Várias origens podem ser separadas por vírgula.
- `FRONTEND_URL`: a mesma URL do site Vercel. Usada nos redirecionamentos do Checkout Pro se pagamentos online forem habilitados.

As credenciais de banco e JWT devem ser cadastradas somente como variáveis secretas no painel, nunca no Git ou no frontend. Na primeira inicialização, as tabelas são criadas e o catálogo de demonstração é inserido. Isso não copia os dados do SQLite local. Depois de publicar, crie a conta do proprietário usando o shell do serviço com `python -m scripts.create_owner`.

### Frontend no Vercel

No projeto Vercel, defina `VITE_API_URL` com a URL HTTPS do Web Service, sem barra final, e publique um novo deployment. `VITE_API_URL` é incorporada ao bundle durante o build; mudar a variável exige novo deployment. Deixe `VITE_MERCADO_PAGO_HABILITADO=false` enquanto as credenciais e o webhook do Mercado Pago não estiverem configurados.

# Pagamento online com Mercado Pago

O checkout online usa o Checkout Pro. O servidor calcula os valores a partir do catálogo e só muda o status de pagamento após validar a assinatura da notificação e consultar o pagamento na API do Mercado Pago.

Para configurar em ambiente de teste:

1. Copie `.env.example` para `.env` dentro da pasta `backend`.
2. No painel de desenvolvedores do Mercado Pago, use as credenciais de teste e preencha `MP_ACCESS_TOKEN` e `MP_WEBHOOK_SECRET` no `.env`. Não envie esses valores por chat e não os coloque no frontend.
3. Configure `MP_WEBHOOK_URL` com uma URL HTTPS pública que aponte para `/pedidos/webhook/mercado-pago`. Em desenvolvimento local, será necessário publicar temporariamente o backend por um túnel HTTPS.
4. Mantenha `MP_ENVIRONMENT=sandbox` para usar o checkout de teste.
5. Reinicie a API para que ela leia as configurações do `.env`.

Sem essas configurações, pedidos em dinheiro continuam disponíveis e a opção de pagamento online informa que ainda não está configurada. Para pagamentos reais, o responsável pela cafeteria deve configurar as credenciais de produção e o endpoint HTTPS no painel do provedor.

## Deploy do backend na Vercel

O código do backend fica na subpasta `sabor-e-cia-backend/` da raiz do repositório. No projeto Vercel, configure **Root Directory** como `sabor-e-cia-backend`. Deixe Build Command e Output Directory nos valores automáticos. A Vercel instala o `requirements.txt` dessa pasta e usa o `index.py`, que exporta a aplicação FastAPI `app` de `app.main`. Para esta aplicação não é necessário `vercel.json` nem uma pasta `api/`.

Configure no painel Vercel, em **Settings > Environment Variables**, para Production (e Preview, se usar):

- `DATABASE_URL`: URL PostgreSQL do Neon. A URL pooled (host contendo `-pooler`) é adequada para as requisições. Não configure SQLite na Vercel.
- `APP_ENV`: `production`.
- `JWT_SECRET_KEY`: chave aleatória forte, guardada somente nas variáveis secretas da Vercel.
- `CORS_ORIGINS`: origem exata do frontend, por exemplo `https://seu-site.vercel.app`, sem barra final. Separe outras origens por vírgulas.
- `FRONTEND_URL`: URL do frontend; também é incluída na lista CORS.

Após publicar, confira `/health`; deve responder `{"status":"ok","database":"ok"}`. `/`, `/docs` e `/openapi.json` também devem responder. Um `503` em `/health` indica que a API está no ar, mas não conseguiu consultar o banco. No projeto Vercel do frontend, defina `VITE_API_URL` com a URL HTTPS deste backend, sem barra final, e faça um novo deploy do frontend.

Se o log continuar mostrando um build muito rápido sem instalar Python nem criar função, confirme que o projeto Vercel está usando o branch com `sabor-e-cia-backend/index.py` e `sabor-e-cia-backend/requirements.txt`, e que **Root Directory** está como `sabor-e-cia-backend`.
