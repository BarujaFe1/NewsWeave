# Testing — NewsWeave

## Backend

```bash
cd backend
python -m venv ../.venv
# Windows: ..\.venv\Scripts\activate
pip install -r requirements-dev.txt
pytest -q
```

Suite hermética (`sqlite:///:memory:` via `conftest.py`):

- health / profile CRUD / patch categorias
- ranking personalizado e determinístico (+ reasons)
- keyword gating e bias crypto→economia
- dedup Levenshtein
- briefing shape + idempotência same-day
- `refresh=true` reconstrói; patch de categorias invalida o dia
- `follow_us_sports` ativa bias esportes
- pipeline health + IngestRun
- corpus eval (dedup/ranking)

## Frontend

```bash
cd frontend
npm ci
npm run lint
npm run typecheck
npm run build
```

## Avaliação rotulada

```bash
python scripts/run_eval.py
```

Ver [`EVALUATION.md`](./EVALUATION.md).

## Critério de regressão

Mudanças em `ranker`, `generator`, `briefing`, `ingestor`, `deduplicator` ou `eval/corpus.json` **devem** manter `pytest` e `run_eval` verdes.
