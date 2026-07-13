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
- ranking personalizado e determinístico
- keyword gating e bias crypto→economia
- dedup Levenshtein
- briefing shape + idempotência same-day
- **`refresh=true` reconstrói**
- **patch de categorias invalida briefing do dia**
- **`follow_us_sports` ativa bias esportes**
- history + sources catalog

## Frontend

```bash
cd frontend
npm ci
npm run lint
npm run typecheck
npm run build
```

## E2E manual (API no ar)

```bash
python scripts/test_flow.py   # requer requests + API :8001
```

## Critério de regressão

Mudanças em `ranker`, `generator`, `briefing` ou `profile` **devem** manter `pytest` verde.
