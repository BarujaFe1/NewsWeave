# Audit Report — NewsWeave

**Data:** 13/07/2026  
**Branch:** `chore/portfolio-quality-pass`  
**Foco:** portfólio público de Felipe Alirio Baruja

---

## Resumo executivo

NewsWeave já era um MVP forte (RSS → dedup → ranking → briefing + Next.js + Vercel/Postgres). Esta passagem corrigiu **bugs de produto** que quebravam a demo ao vivo (cache do briefing no mesmo dia após ingest/fontes), falhas de personalização no quiz, cores de tags, UX de loading/erro, e fechou lacunas de portfólio (`docs/`, CI, `.env.example`, testes novos).

**Nota atual:** **9.1 / 10** (S-tier pass: pipeline health + eval corpus + reasons)  
**Nota quality pass anterior:** 8.6 / 10  
**Bloqueio para 9.5+:** redeploy público alinhado à branch + screenshot `/pipeline` + auth leve (opcional)

---

## Principais riscos

| Severidade | Risco | Status |
|---|---|---|
| Alto | “Atualizar notícias” / salvar fontes não regenerava o briefing do dia | **Corrigido** (`refresh=true` + invalidação) |
| Médio | Q7 do quiz gravava NBA/NFL em `follow_tennis` | **Corrigido** (`follow_us_sports`) |
| Médio | `POST /api/ingest` público sem freio | **Mitigado** (cooldown 20s + `INGEST_TOKEN` opcional) |
| Médio | Sem CI pública | **Corrigido** |
| Baixo | TagBadge cinza (keys erradas) | **Corrigido** |
| Baixo | Perfil ignorava `name` no create schema | **Corrigido** |
| Info | Sem auth real (demo localStorage `user_id`) | Documentado |

---

## Quick wins feitos

1. Refresh de briefing + invalidação ao mudar categorias  
2. Quiz / ranking US sports  
3. Empty/loading/error states  
4. Tag colors por category id  
5. Suite `docs/` + CI + requirements-dev  
6. Testes de refresh / invalidação / name / us sports  

---

## Melhorias estruturais

- Pipeline de domínio já bem separado (`ingestor` / `deduplicator` / `ranker` / `generator`)
- Idempotência diária preservada; refresh explícito quando o usuário pede atualização
- Dev deps isoladas em `requirements-dev.txt`

---

## Bugs encontrados

1. Cache same-day bloqueava ingest e fontes  
2. Campo errado no quiz Q7  
3. Schema Pydantic sem `name`  
4. TagBadge com labels legacy  
5. Telas history/sources com loading preto vazio  
6. Onboarding engolia erro de submit  

---

## Plano / checklist

- [x] Instala e testa backend  
- [x] Bugs principais corrigidos  
- [x] Docs + CI + README  
- [x] `.env.example` / `.gitignore`  
- [ ] Confirmar frontend lint/typecheck/build nesta máquina  
- [ ] Redeploy Vercel após merge  

Detalhes operacionais: [`HANDOFF.md`](./HANDOFF.md)
