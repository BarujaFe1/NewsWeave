# Technical Decisions — NewsWeave

## 1. Ranking por regras (sem LLM na V1)

**Decisão:** score determinístico (categoria, keywords opt-in, time, recência).  
**Por quê:** explicável, barato, testável — melhor narrativa de portfólio que “caixa-preta”.  
**Trade-off:** menos “mágico”; sem resumo generativo.

## 2. Idempotência diária + refresh explícito

**Decisão:** `/briefing/today` reutiliza o briefing UTC do dia; `refresh=true` (e patch de categorias) invalida e reconstrói.  
**Por quê:** evita spam de rows; ainda permite “Atualizar notícias” funcionar.  
**Trade-off:** histórico guarda snapshots, não um stream contínuo.

## 3. Offline seed + Postgres em produção

**Decisão:** `seed_demo.py` / auto-seed Vercel para demo; `DATABASE_URL` Postgres na prod.  
**Por quê:** SQLite em `/tmp` serverless é efêmero.  
**Trade-off:** dois modos de dados a explicar em entrevista.

## 4. Sem autenticação na V1

**Decisão:** `user_id` no localStorage.  
**Por quê:** MVP demoável em minutos.  
**Trade-off:** perfis adivinháveis; documentado como limite consciente. Mitigações futuras: magic link / Clerk.

## 5. Dedup só por título

**Decisão:** Levenshtein `ratio > 0.85`.  
**Por quê:** simples e eficaz para RSS.  
**Trade-off:** não normaliza URL nem clustering multi-fonte avançado.

## 6. Cooldown / token opcional no ingest

**Decisão:** 20s entre ingestões + `INGEST_TOKEN` opcional.  
**Por quê:** endpoint público não deve martelar feeds.  
**Trade-off:** não é auth completa.

## 7. Alembic listado mas não usado

**Decisão:** `ensure_schema` + `ALTER` aditivos.  
**Por quê:** schema pequeno e estável.  
**Trade-off:** migrations formais ficam no roadmap; `alembic` pode ser removido ou adotado.
