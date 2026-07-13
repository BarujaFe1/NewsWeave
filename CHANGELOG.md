# Changelog — NewsWeave

## 1.1.0 — 2026-07-13 (chore/portfolio-quality-pass)

### Added
- `GET /api/pipeline/health` + UI `/pipeline` (observabilidade de ingestão)
- Persistência de `IngestRun` (artigos adicionados, feeds ok/falha, duração)
- Corpus rotulado `backend/eval/corpus.json` + `scripts/run_eval.py`
- Reasons explicáveis no ranking (`reasons[]` no TOP 15)
- `normalize_link` (strip UTM) na ingestão
- Docs: PORTFOLIO_HANDOFF, DEMO_WALKTHROUGH, EVALUATION
- CI GitHub Actions (pytest + frontend lint/typecheck/build)

### Fixed
- Refresh do briefing após ingest / mudança de categorias
- Quiz Q7 (NBA/NFL → `follow_us_sports`)
- Persistência de `name` no create profile
- TagBadge com category ids reais
- Empty/loading/error states

### Notes
- Deploy público em https://newsweave.vercel.app pode ainda servir build anterior a este release até merge + redeploy.
