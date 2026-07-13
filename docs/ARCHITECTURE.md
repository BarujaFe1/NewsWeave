# Architecture — NewsWeave

## Visão

Monorepo **FastAPI + Next.js** que transforma feeds RSS em um **briefing diário personalizado**.

```txt
┌──────────────┐     /api/*      ┌─────────────────────────────┐
│  Next.js UI  │ ──────────────► │  FastAPI (Vercel Service)   │
│  App Router  │ ◄────────────── │  routers + services          │
└──────────────┘                 └──────────────┬──────────────┘
                                                │
                                                ▼
                                     SQLite (local) / Postgres
```

## Pipeline de dados

```txt
RSS (sources.json) ou seed_demo
  → ingest (httpx + feedparser, idempotente por link)
  → artigos normalizados
  → janela recente 48h (fallback se esparsa)
  → score (bias de categoria + keywords gated + time + recência UTC)
  → filtro enabled_categories
  → dedup Levenshtein (títulos)
  → Briefing (top_15 + radar) persistido
  → UI
```

## Módulos backend

| Módulo | Papel |
|---|---|
| `routers/profile.py` | CRUD leve de preferências |
| `routers/ingest.py` | Dispara ingestão (cooldown / token opcional) |
| `routers/briefing.py` | Today (idempotente + `refresh`), history, detail |
| `routers/sources.py` | Catálogo de categorias/feeds |
| `services/ingestor.py` | Fetch + normalize |
| `services/deduplicator.py` | Near-duplicate titles |
| `services/ranker.py` | Scoring determinístico |
| `services/generator.py` | Persistência + shape da resposta |

## Frontend

Rotas: `/` · `/onboarding` · `/briefing` · `/history` · `/sources`  
Estado de sessão: `localStorage.newsweave_user_id` (demo sem login).

## Deploy

`vercel.json` define dois services (frontend Next + backend FastAPI) com rewrite `/api/*` → backend.
