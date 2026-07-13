# Evaluation — Dedup & Ranking

## Por quê

Para não depender só de “parece bom”: um corpus rotulado prova que deduplicação e ranking se comportam como o domínio exige.

## Artefatos

| Artefato | Papel |
|---|---|
| `backend/eval/corpus.json` | Pares dedup + casos de ranking |
| `backend/eval/run_eval.py` | Métricas (accuracy/precision/recall) |
| `scripts/run_eval.py` | Entrypoint na raiz |
| `backend/tests/test_eval_corpus.py` | Gate de regressão no CI |

## Como rodar

```bash
# na raiz
python scripts/run_eval.py

# ou
cd backend && python -m eval.run_eval
cd backend && pytest tests/test_eval_corpus.py -q
```

## Métricas

**Dedup:** cada par tem `should_duplicate`. Predição = Levenshtein ratio > 0.85.  
Reporta accuracy, precision, recall, FP/FN.

**Ranking:** perfil + artigos sintéticos → top scores. Asserts do tipo:
- top-3 contém keywords esperadas;
- primeiro título não é irrelevante;
- fan de Corinthians sobe histórias do time.

## Barra atual (CI)

- Dedup accuracy ≥ 0.85 e FP = 0
- Ranking: 100% dos cases do corpus
