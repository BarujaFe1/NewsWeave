# Demo walkthrough (3–5 min)

Roteiro para entrevista / portfólio. Use seed offline se a rede RSS estiver instável.

## Preparação (30s)

```bash
python scripts/seed_demo.py --with-demo-user
# frontend + backend locais OU https://newsweave.vercel.app
```

## Roteiro

1. **Landing (20s)** — “Pipeline RSS → dedup → ranking → briefing, não agregador genérico.”
2. **Demo rápido (60s)** — 8 perguntas; destacar preferências (crypto/IA/time).
3. **Briefing (90s)** — TOP 15 com **score** e linha **Por quê** (bias/keyword/recência).
4. **Pipeline (60s)** — `/pipeline`: status, última ingestão, artigos por categoria, falhas de feed.
5. **Fontes (30s)** — desligar uma categoria, salvar, voltar; briefing regenera.
6. **Eval (30s, opcional terminal)** — `python scripts/run_eval.py` → accuracy dedup/ranking.

## Frases úteis

- “Ranking determinístico e testável; sem LLM na V1 de propósito.”
- “Idempotência diária + `refresh` explícito depois de ingest.”
- “Corpus rotulado mede precision/recall do dedup e casos de ranking.”

## Não dizer

- “Enterprise / produção com auth completa” — demo sem login.
- “IA generativa” — não há.
- “100% dos feeds sempre ok” — RSS de terceiros falha; por isso o painel.
