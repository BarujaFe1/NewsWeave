# Deployment — NewsWeave

## Produção

- **URL:** https://newsweave.vercel.app  
- **Plataforma:** Vercel Services (`vercel.json`)
  - `frontend/` → Next.js
  - `backend/` → FastAPI `app.main:app`
  - Rewrite: `/api/(.*)` → backend

## Variáveis (Vercel)

| Var | Onde | Notas |
|---|---|---|
| `DATABASE_URL` | backend | Postgres (Neon etc.) |
| `CORS_ORIGINS` | backend | Incluir domínio prod |
| `SEED_DEMO` | backend | `1` default; `0` para desligar |
| `INGEST_TOKEN` | backend | Opcional |
| `NEXT_PUBLIC_API_URL` | frontend | **vazio** em prod (same-origin `/api`) |

## Local

```bash
# backend
pip install -r backend/requirements.txt
cd backend && uvicorn app.main:app --port 8001 --reload

# frontend
cd frontend && npm install && npm run dev
# frontend/.env.local → NEXT_PUBLIC_API_URL=http://localhost:8001
```

Windows: `start.bat`.

## Demo offline

```bash
python scripts/seed_demo.py --with-demo-user
```

## Checklist pós-deploy

1. Health: `/api/health`  
2. Landing → Demo rápido → Briefing  
3. Atualizar notícias (ou seed) e ver TOP 15 mudar  
4. Toggle categoria em `/sources` e voltar ao briefing  
5. Histórico lista o snapshot do dia  
