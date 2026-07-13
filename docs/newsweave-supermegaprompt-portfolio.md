# Supermegaprompt — NewsWeave
# Pronto para consolidação mestres de portfólio · 2026-07-13

---

## 1. Identidade profissional

- **Nome:** Felipe Alírio Baruja (BarujaFe / BarujaFe1)
- **Perfil:** desenvolvedor de software; estudante de Estatística / Ciência de Dados (USP)
- **Vagas-alvo deste projeto:** analytics engineering, engenharia de dados (júnior/pleno junior), produto de dados, full-stack analítico
- **Não é o melhor fit único para:** ML research / LLM engineer (não há modelo generativo na V1)
- **Portfólio pessoal:** https://barujafe.vercel.app/
- **GitHub:** https://github.com/BarujaFe1
- **LinkedIn:** https://www.linkedin.com/in/barujafe/

---

## 2. Descrição honesta do projeto

**NewsWeave** é um monorepo FastAPI + Next.js que transforma feeds RSS em um **briefing diário personalizado**.

Fluxo real:
1. Onboarding (quiz 8 ou 50) → preferências persistidas
2. Ingestão RSS (catálogo ~19 feeds / 8 categorias) ou seed offline
3. Deduplicação de títulos (Levenshtein > 0.85)
4. Ranking determinístico (bias de categoria, keywords gated, time, recência UTC)
5. Briefing TOP 15 + radar, idempotente no dia UTC, com `refresh` explícito
6. Histórico, fontes, **painel `/pipeline`**, reasons por item, corpus de avaliação

**Não é:** agregador infinito, app com login enterprise, produto com IA generativa, scraper HTML.

---

## 3. Problema, usuários e valor

| Dimensão | Conteúdo |
|---|---|
| Problema | Excesso de feeds; mesma história repetida; falta de síntese diária personalizada |
| Usuários | Profissionais/estudantes que querem um briefing enxuto; recrutadores avaliando pipeline |
| Valor | Preferências → ranking explicável → leitura estruturada + observabilidade |
| Diferencial de portfólio | Mostra **pipeline + produto + eval**, não só UI sobre API |

---

## 4. Stack e arquitetura real

- **Frontend:** Next.js 16 (App Router), React 19, TypeScript, Tailwind v4, Framer Motion
- **Backend:** FastAPI, SQLAlchemy 2, Pydantic v2, feedparser, httpx, python-Levenshtein
- **DB:** SQLite local / Postgres em produção (`DATABASE_URL`)
- **Deploy:** Vercel Services (`frontend/` + `backend/`), rewrite `/api/*`
- **Testes:** Pytest (in-memory) + corpus eval; frontend lint/typecheck/build
- **CI:** `.github/workflows/ci.yml`

Arquitetura resumida: `RSS/seed → ingestor → articles → ranker(+reasons) → dedup → briefing → UI` + `IngestRun` / `/pipeline/health`.

---

## 5. Estado before / after (S-tier pass)

### Before (pós quality pass ~8.6)
- Refresh/categorias corrigidos, CI e docs básicas ok
- Sem painel de ingestão
- Sem corpus rotulado público
- Ranking com score, sem reasons na UI
- Deploy público possivelmente atrás da branch

### After (este passe)
- `/pipeline` + `GET /api/pipeline/health` + modelo `IngestRun`
- `backend/eval/corpus.json` + `scripts/run_eval.py` + testes de regressão
- `reasons[]` no TOP 15 (UI “Por quê”)
- `normalize_link` (UTM)
- Docs: EVALUATION, DEMO_WALKTHROUGH, PORTFOLIO_HANDOFF, CHANGELOG
- Posicionamento explícito: **prova de pipeline**, não só agregador

**Branch:** `chore/portfolio-quality-pass`  
**Repo:** https://github.com/BarujaFe1/NewsWeave

---

## 6. Bugs corrigidos e decisões (acumulado)

### Bugs / fixes relevantes
- Cache same-day bloqueava “Atualizar notícias” → `refresh=true` + invalidação
- Quiz Q7 NBA/NFL → `follow_us_sports`
- `name` ignorado no schema de create
- TagBadge com keys erradas
- Empty/loading/error states
- Observabilidade ausente → painel + persistência de runs

### Decisões
- Sem LLM na V1 (explicabilidade > magia)
- Idempotência diária + refresh explícito
- Dedup por título (pragmático) + strip UTM no link
- Eval corpus como gate de qualidade
- Demo sem auth (localStorage `user_id`)

---

## 7. Testes, CI, deploy e evidências

### Gates locais (última corrida neste passe)
- `pytest`: **33 passed** (inclui eval + pipeline)
- Frontend: lint + typecheck + build OK (validar de novo após UI `/pipeline`)

### Comandos
```bash
cd backend && pytest -q
python scripts/run_eval.py
cd frontend && npm run lint && npm run typecheck && npm run build
```

### Deploy
- Live: https://newsweave.vercel.app
- **Evidência 13/07/2026:** `/api/health` público = `{"status":"ok"}` sem `version`/`db` → **build antigo**. Features novas só após merge + redeploy.
- Verificar pós-redeploy: `/api/health` com `version`, `/api/pipeline/health`, UI `/pipeline`

### Assets
- `assets/screenshots/01-landing.png` … `05-history.png`
- `assets/hero-cover.png`, `assets/social-preview.png`, `assets/icon.png`
- **Pendente:** screenshot dedicado de `/pipeline`

---

## 8. Screenshots e assets disponíveis

| Asset | Uso |
|---|---|
| screenshots 01–05 | README / case study |
| hero-cover / social-preview | GitHub social |
| icon | Favicon / avatar projeto |
| (novo) `/pipeline` | Capturar após redeploy |

Sem PII real: dados demo/seed.

---

## 9. Claims permitidos vs proibidos

### Permitidos
- “Pipeline RSS → dedup → ranking por regras → briefing diário”
- “Ranking determinístico e explicável (reasons)”
- “Corpus rotulado avalia dedup/ranking”
- “Painel de saúde da ingestão”
- “MVP full-stack FastAPI + Next.js com CI”
- “Demo offline via seed”

### Proibidos / evitar
- “Enterprise”, “produção com auth completa”
- “IA / LLM / machine learning model” (salvo keywords de notícias)
- “Scraping de HTML”
- “100% uptime de feeds RSS”
- Afirmar que o **site público já tem** `/pipeline` antes do redeploy

---

## 10. Limitações e roadmap

### Limitações
- Sem autenticação real
- Dedup não faz clustering multi-fonte avançado
- Dependência de feeds de terceiros
- SQLite local vs Postgres prod (dois modos)
- Alembic listado historicamente; schema via `ensure_schema`

### Roadmap curto
1. Merge + redeploy
2. Screenshot `/pipeline`
3. Auth leve (magic link / Clerk) se for prioridade
4. Reasons ainda mais legíveis (“categoria economia + keyword Bitcoin”)
5. Remover deps mortas (alembic/aiosqlite) ou adotar migrations

---

## 11. Copy recomendada

### Card (1 linha)
**NewsWeave** — Pipeline de curadoria: RSS, dedup, ranking explicável e briefing diário (FastAPI + Next.js).

### Case study (3 frases)
NewsWeave resolve o excesso de feeds com um briefing diário personalizado. O valor técnico está no pipeline: ingestão idempotente, deduplicação avaliada por corpus, ranking por regras com reasons e um painel de saúde da ingestão. É uma peça de portfólio para vagas de analytics engineering e produto de dados — honesta sobre ser MVP sem LLM e sem auth.

### CV (bullet)
NewsWeave (FastAPI/Next.js): pipeline RSS→dedup→ranking→briefing; eval corpus; observabilidade de ingestão; CI.

### Entrevista (60s)
“Monte um briefing diário personalizado a partir de RSS. Mostro o TOP 15 com score e ‘por quê’, o painel de pipeline com a última ingestão, e o `run_eval` que mede dedup e ranking. Escolhi regras em vez de LLM para manter o sistema auditável e testável.”

---

## 12. Integração ao portfólio sem sobreposição

| Projeto | Espaço |
|---|---|
| **NewsWeave** | Pipeline textual + produto de dados + eval |
| **VerboHino** | Mobile/Expo, gamificação, offline content |
| Outros analytics | Se houver dashboard estatístico, deixe NewsWeave como “data product end-to-end” |

Não competir com projetos de ML: NewsWeave vende **clareza de ranking e qualidade de ingestão**.

Ordem sugerida na home: NewsWeave (destaque dados) · VerboHino (destaque mobile) · …

---

## 13. Links canônicos

- Repo: https://github.com/BarujaFe1/NewsWeave
- Branch de trabalho: `chore/portfolio-quality-pass`
- Demo: https://newsweave.vercel.app
- Portfólio: https://barujafe.vercel.app/
- Docs chave no repo: `docs/PORTFOLIO_HANDOFF.md`, `docs/DEMO_WALKTHROUGH.md`, `docs/EVALUATION.md`, `CHANGELOG.md`

---

## 14. BLOCO PARA CONSOLIDAÇÃO MESTRE

```yaml
project_id: newsweave
display_name: NewsWeave
owner: Felipe Alírio Baruja
tier: S
portfolio_role: destaque_analytics_data_product
status: branch_ahead_of_public_deploy
public_demo_synced: false  # confirmar após redeploy
stack:
  - FastAPI
  - SQLAlchemy
  - SQLite/Postgres
  - Next.js
  - TypeScript
  - RSS
domains:
  - data_pipeline
  - personalization
  - explainable_ranking
  - product_ui
key_proofs:
  - pipeline_health_ui
  - ingest_run_persistence
  - labeled_eval_corpus
  - ranking_reasons
  - pytest_ci
 canonical_urls:
  repo: https://github.com/BarujaFe1/NewsWeave
  demo: https://newsweave.vercel.app
  portfolio: https://barujafe.vercel.app/
claims_allowed:
  - rss_to_briefing_pipeline
  - rule_based_explainable_ranking
  - dedup_and_ranking_evaluation
  - ingest_observability
claims_forbidden:
  - llm_powered
  - enterprise_auth
  - html_scraping
  - perfect_feed_uptime
limitations:
  - no_real_auth
  - title_based_dedup
  - third_party_rss_dependency
  - public_deploy_may_lag_branch
interview_hook: >
  Mostro briefing com reasons, painel /pipeline e run_eval
  como prova de pipeline de dados + produto.
card_copy: >
  NewsWeave — Pipeline de curadoria: RSS, dedup, ranking
  explicável e briefing diário (FastAPI + Next.js).
next_actions:
  - merge_pr
  - redeploy_vercel
  - verify_pipeline_health_public
  - capture_pipeline_screenshot
supermegaprompt_path: C:\dev\prompts_para_port\newsweave-supermegaprompt-portfolio.md
```
