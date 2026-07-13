# Portfolio Handoff — NewsWeave (S-tier pass)

**Data:** 13/07/2026  
**Branch:** `chore/portfolio-quality-pass`  
**Autor do projeto:** Felipe Alírio Baruja

---

## Before → After

| Antes | Depois |
|---|---|
| Briefing “parece mágico” | Reasons por item + corpus de eval |
| Ingest caixa-preta | `/pipeline` + `IngestRun` persistido |
| Quality pass 8.6 sem observabilidade | Painel + métricas dedup/ranking |
| Deploy publicável mas branch à frente de `origin/main` | Documentado; precisa merge+redeploy |

## O que este projeto demonstra (vagas alvo)

Analytics engineering / data product / full-stack analítico:
- ingestão idempotente;
- qualidade de dados (dedup + eval);
- ranking explicável;
- API + UI de produto;
- CI e demo reproduzível.

## Comandos de evidência

```bash
cd backend && pytest -q
python scripts/run_eval.py
cd frontend && npm run lint && npm run typecheck && npm run build
```

## Deploy

- Canônico: https://newsweave.vercel.app  
- **Atenção:** em 13/07/2026 o `/api/health` público retornava `{"status":"ok"}` **sem** `version`/`db` → build anterior ao commit desta branch. Claims de features novas (pipeline, reasons, refresh) só são garantidos após merge + redeploy.

## Limitações honestas

- Sem autenticação (localStorage `user_id`)
- Sem LLM
- Dedup por título (+ normalize UTM no link)
- Feeds RSS de terceiros podem falhar

## Próximos passos

1. Merge PR → redeploy Vercel  
2. Confirmar `/api/health` com `version` e `/api/pipeline/health`  
3. Capturar screenshot novo de `/pipeline`  
4. Auth leve (opcional)

## Recomendação de portfólio

**DESTAQUE** para vagas de dados/produto analítico — desde que o deploy esteja atualizado.  
Se o site público ficar velho, trate como **selecionado com asterisco** até o redeploy.
