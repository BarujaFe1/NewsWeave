# Handoff — Portfolio Quality Pass (NewsWeave)

**Branch:** `chore/portfolio-quality-pass`  
**Data:** 13/07/2026  
**Repo:** https://github.com/BarujaFe1/NewsWeave

---

## O que foi encontrado

- MVP maduro: pipeline RSS, ranking, briefing, screenshots e README já fortes no `main`.
- Lacunas: sem `docs/`, sem CI, bug de cache same-day após ingest/fontes, quiz Q7 errado, TagBadge, UX vazia em history/sources, `name` ignorado no create schema.
- Sem segredos no git; `.db` já ignorado.

## O que foi corrigido

1. `GET /api/briefing/today?refresh=true` + `invalidate_today_briefing`
2. Patch de `enabled_categories` invalida briefing de hoje
3. Frontend chama refresh após ingest
4. Quiz Q7 → `follow_us_sports` (+ coluna / schema / ranker)
5. `name` no `UserProfileSchema`
6. TagBadge mapeia ids reais (`economia`, `tech`, …)
7. Loading/erro/empty states (onboarding, briefing, history, sources)
8. Cooldown + `INGEST_TOKEN` opcional no ingest
9. Recência do ranker em UTC

## O que foi melhorado

- Docs: Audit, Architecture, Technical Decisions, Testing, Deployment, Handoff
- CI GitHub Actions (pytest + lint/typecheck/build)
- `requirements-dev.txt`, script `typecheck`, `.env.example`, `.gitignore`
- Testes novos cobrindo refresh / invalidação / us sports / name

## Comandos rodados

```bash
pip install -r backend/requirements-dev.txt
cd backend && pytest -q          # 26 passed
cd frontend && npm ci && npm run lint && npm run typecheck && npm run build
```

Node/Next build: OK (rotas `/`, `/briefing`, `/history`, `/onboarding`, `/sources`).  
Pytest: **26 passed**.

## O que ainda falta

- Auth real (fora do escopo V1)
- Dedup por URL canônica
- Reasons legíveis por item no ranking
- Remover ou adotar Alembic de verdade
- Redeploy Vercel após merge

## Riscos restantes

- Ingest público ainda abusável com distribuição (mitigado por cooldown/token)
- `user_id` adivinhável
- Bundle de feeds depende de disponibilidade RSS de terceiros

## Próximos passos

1. Abrir PR da branch  
2. CI verde → merge  
3. Redeploy Vercel  
4. Walkthrough de 3 min no portfólio (demo rápido → refresh → sources)

## Sugestões de portfólio

- Card: “NewsWeave — briefing diário personalizado · FastAPI + Next.js · ranking explicável”
- Em entrevista: mostrar score, idempotência diária e o bug de refresh que você corrigiu

## Mensagem de commit

```txt
chore: improve portfolio quality, docs, tests and stability
```
