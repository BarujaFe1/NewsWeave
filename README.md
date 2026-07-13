<div align="center">
  <img src="./assets/icon.png" alt="NewsWeave Logo" width="120" height="120" />

  <h1>NewsWeave</h1>

  <p><strong>Curadoria personalizada de notícias que transforma excesso de informação em briefing diário claro.</strong></p>
  <p><strong>Personalized news curation that turns information overload into a clear daily briefing.</strong></p>

  <p>
    <a href="#1-visão-geral--overview">PT-BR / English Overview</a> •
    <a href="#-product-preview">Preview</a> •
    <a href="#-screenshots">Screenshots</a> •
    <a href="#️-stack--tecnologias">Stack</a> •
    <a href="#-arquitetura--architecture">Architecture</a> •
    <a href="#-quick-start--início-rápido">Quick Start</a> •
    <a href="#-autor--author">Author</a>
  </p>

  <p>
    <img alt="Next.js" src="https://img.shields.io/badge/Next.js-16-000000?style=for-the-badge&logo=nextdotjs" />
    <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-React-3178C6?style=for-the-badge&logo=typescript&logoColor=white" />
    <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" />
    <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-API-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
    <img alt="SQLAlchemy" src="https://img.shields.io/badge/SQLAlchemy-ORM-D71F00?style=for-the-badge" />
    <img alt="RSS Pipeline" src="https://img.shields.io/badge/RSS-Pipeline-F97316?style=for-the-badge" />
  </p>

  <p>
    <a href="https://newsweave.vercel.app"><strong>🌐 Live Demo</strong></a> •
    <a href="https://barujafe.vercel.app/"><strong>Portfólio</strong></a> •
    <a href="https://github.com/BarujaFe1"><strong>GitHub</strong></a> •
    <a href="https://www.linkedin.com/in/barujafe/"><strong>LinkedIn</strong></a>
  </p>
</div>

<p align="center">
  <img src="./assets/hero-cover.png" alt="NewsWeave product overview" width="100%" />
</p>

---

## 1. Visão Geral / Overview

O **NewsWeave** é um produto de curadoria personalizada de notícias criado para transformar excesso de informação em um briefing diário claro, útil e fácil de escanear.

Ele automatiza um fluxo completo de **ingestão RSS, normalização, deduplicação, ranking por regras, geração de briefing e histórico**. Em vez de mais um feed infinito, o NewsWeave entrega uma experiência editorial focada: top 15 do dia + radar por categoria, adaptado ao perfil do usuário.

O projeto foi desenvolvido por **Felipe Alirio Baruja** como peça âncora de portfólio, combinando engenharia full-stack, pipeline de dados textuais e produto com escopo de MVP protegido.

> **Product Thesis**  
> *Scattered information in. Clear daily briefing out.*  
> Escolha preferências e categorias. Receba um briefing diário personalizado, estruturado e **explicável** — sem LLM na V1, com ranking determinístico, reasons por item, corpus de avaliação e painel de saúde da ingestão.

---

## ✨ Product Preview

<p align="center">
  <img src="./assets/screenshots/03-briefing.png" alt="NewsWeave daily briefing" width="100%" />
</p>

O NewsWeave apresenta uma UI dark editorial: greeting, citação estoica opcional, TOP 15 ranqueado, radar agrupado por categoria e ações para atualizar notícias, histórico e fontes.

---

## 2. Por que este projeto importa? / Why this project matters

* **Ruído é o problema real:** Acompanhar notícias hoje exige abrir várias fontes, comparar coberturas e filtrar a mesma história repetida.
* **Ranking explicável > magia opaca:** A V1 usa regras determinísticas (categoria, keywords, recência, time) — testáveis, auditáveis e adequadas a portfólio.
* **MVP terminável:** Escopo protegido: RSS-only, sem scraping HTML, sem chat, sem ML. O que está no README bate com o que está no código.
* **Demo offline + deploy público:** `seed_demo.py` permite demo sem rede; a versão em produção roda em Vercel com Postgres.

---

## 🧠 O diferencial do NewsWeave / What makes NewsWeave different

### Português
O NewsWeave não é um agregador genérico. Ele combina ingestão, deduplicação e ranking personalizado em uma experiência de briefing.

Ele mostra:
- quais histórias importam *para você*;
- score de relevância por item;
- radar complementar por categoria;
- histórico de briefings anteriores;
- controle explícito de categorias/fontes.

### English
NewsWeave is not a generic aggregator. It combines ingestion, deduplication and personalized ranking into a briefing experience.

It shows:
- which stories matter *to you*;
- a relevance score per item;
- a complementary radar by category;
- history of previous briefings;
- explicit category/source control.

---

## 🎯 Problema que resolve / The problem it solves

Quem acompanha notícias com frequência enfrenta:
- tempo demais pulando entre sites;
- a mesma história repetida em várias fontes;
- filtro manual de relevância;
- falta de um formato diário estruturado;
- ausência de histórico e preferências persistentes.

O **NewsWeave** cria uma camada organizada entre o RSS bruto e a leitura útil do dia.

---

## 🧩 Proposta / Analytical Pipeline

```txt
Quiz de perfil / Demo rápido
  ↓
Preferências + categorias habilitadas
  ↓
Ingestão RSS (19 feeds / 8 categorias) ou seed offline
  ↓
Normalização de artigos
  ↓
Deduplicação (Levenshtein em títulos)
  ↓
Ranking determinístico por regras
  ↓
Briefing diário (top 15 + radar)
  ↓
Histórico persistido + UI dark editorial
```

---

## 📸 Screenshots

<table>
  <tr>
    <td width="50%">
      <img src="./assets/screenshots/01-landing.png" alt="NewsWeave landing" />
      <br />
      <sub><strong>Landing</strong> — demo rápido (8 perguntas) ou quiz completo (50).</sub>
    </td>
    <td width="50%">
      <img src="./assets/screenshots/02-onboarding-quick.png" alt="NewsWeave onboarding" />
      <br />
      <sub><strong>Onboarding</strong> — quiz binário com atalhos S/N e barra de progresso.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="./assets/screenshots/03-briefing.png" alt="NewsWeave briefing" />
      <br />
      <sub><strong>Briefing</strong> — TOP 15 ranqueado, score, fonte, link e citação estoica.</sub>
    </td>
    <td width="50%">
      <img src="./assets/screenshots/04-sources.png" alt="NewsWeave sources" />
      <br />
      <sub><strong>Fontes</strong> — toggle de categorias RSS que entram no ranking.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="./assets/screenshots/05-history.png" alt="NewsWeave history" />
      <br />
      <sub><strong>Histórico</strong> — briefings anteriores com preview e drill-down.</sub>
    </td>
    <td width="50%">
      <img src="./assets/hero-cover.png" alt="NewsWeave radar and cards" />
      <br />
      <sub><strong>Experiência editorial</strong> — cards dark, tags por categoria e radar.</sub>
    </td>
  </tr>
</table>

---

## 📌 Estudo de Caso / Case Study

### 📌 Estudo de Caso: Briefing personalizado offline
Com `scripts/seed_demo.py --with-demo-user`, o banco recebe ~30 artigos sintéticos recentes em 8 categorias. Um perfil com interesse em cripto, IA e Corinthians gera um TOP 15 onde histórias alinhadas sobem de score (bias de categoria + keywords + recência), enquanto categorias desabilitadas em `/sources` saem do ranking.

### 📌 Case Study: Offline personalized briefing
With `scripts/seed_demo.py --with-demo-user`, the database gets ~30 recent synthetic articles across 8 categories. A profile interested in crypto, AI and Corinthians produces a TOP 15 where matching stories rise in score (category bias + keywords + recency), while categories disabled in `/sources` leave the ranking.

---

## 🧭 Visual Story / Jornada do produto

```txt
1. Abrir a landing e escolher Demo rápido ou Quiz completo
2. Responder preferências (8 ou 50 perguntas)
3. Ver o briefing do dia (top 15 + radar)
4. Ajustar categorias em /sources
5. Atualizar notícias (ingest RSS) ou usar seed offline
6. Revisitar briefings anteriores em /history
7. Resetar perfil e repetir o fluxo
```

---

## ⚙️ Funcionalidades Principais / Core Features

### Onboarding personalizado
Quiz completo (50) ou demo rápido (8), com persistência de perfil via API.

### Ranking determinístico
Bias por categoria, keywords gated por preferência, bônus de time e recência (janela 48h com fallback).

### Deduplicação
Similaridade de títulos com Levenshtein (`ratio > 0.85`) para colapsar coberturas quase idênticas.

### Briefing diário
TOP 15 + radar, idempotente no mesmo dia UTC, com citação estoica opcional.

### Fontes & Histórico
UI de categorias (`/sources`) e histórico (`/history`) com API de detalhe por briefing.

### Demo offline + deploy
Seed determinístico sem rede; produção em Vercel (Next.js + FastAPI Services) com Postgres.

### Observabilidade do pipeline
Tela `/pipeline` + `GET /api/pipeline/health`: última ingestão, feeds ok/falha, artigos por categoria, engine do banco.

### Avaliação de qualidade (dedup/ranking)
Corpus rotulado em `backend/eval/corpus.json`; rode `python scripts/run_eval.py` ou `pytest tests/test_eval_corpus.py`.

---

## 🛠️ Stack / Tecnologias

### Frontend
- **Framework:** Next.js 16 (App Router) & React 19
- **Linguagem:** TypeScript (strict)
- **Estilização:** Tailwind CSS v4
- **Motion / Ícones:** Framer Motion & Lucide

### Backend
- **Framework API:** FastAPI & Uvicorn (Python 3.12)
- **ORM:** SQLAlchemy 2.0
- **Validação:** Pydantic v2
- **Ingestão:** feedparser + httpx (timeout + User-Agent)
- **Deduplicação:** python-Levenshtein
- **Banco:** SQLite (local) / PostgreSQL (produção via `DATABASE_URL`)
- **Testes:** Pytest (suite hermética in-memory)

---

## 🧱 Arquitetura / Architecture

Monorepo simples e desacoplado:

```text
NewsWeave/
├── frontend/                 # Next.js 16 (App Router)
│   ├── app/                  # /, /onboarding, /briefing, /history, /sources
│   ├── components/           # BriefingCard, QuizCard, TagBadge, ...
│   └── lib/                  # api.ts, profile.ts
│
├── backend/
│   ├── app/
│   │   ├── routers/          # profile, ingest, briefing, sources, pipeline
│   │   ├── services/         # ingestor, deduplicator, ranker, generator
│   │   └── models/           # User, Article, Briefing, IngestRun
│   ├── eval/                 # corpus + métricas dedup/ranking
│   ├── data/sources.json
│   └── tests/
│
├── data/sources.json
├── scripts/                  # seed_demo, run_eval, test_flow
├── docs/
├── assets/
├── vercel.json
└── README.md
```

---

## 🔁 Data Flow Pipeline

```txt
RSS feeds / Demo seed
  ↓
Parse + normalize (title, link, summary, category, published_at)
  ↓
Idempotent insert by link
  ↓
Candidate window (48h, fallback if sparse)
  ↓
Score (category bias / ignore + keywords + team + recency)
  ↓
Filter by enabled_categories
  ↓
Deduplicate near-duplicate titles
  ↓
Persist Briefing (top_15 + radar)
  ↓
Next.js UI
```

---

## 🚀 Quick Start / Início Rápido

### Pré-requisitos
- **Node.js** 18+ (repo validado com Node 24)
- **Python** 3.12+
- **Git**

### Opção 1 — Windows (`start.bat`)
```bat
start.bat
```
Sobe backend em `8001`, frontend em `3000` e abre o navegador.

### Opção 2 — Manual

#### Backend
```bash
git clone https://github.com/BarujaFe1/NewsWeave.git
cd NewsWeave
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

#### Frontend
```bash
cd frontend
npm install
# opcional: NEXT_PUBLIC_API_URL=http://localhost:8001 em .env.local
npm run dev
```

Acesse:
```txt
Frontend:  http://localhost:3000
Backend:   http://localhost:8001
API Docs:  http://localhost:8001/docs
Live Demo: https://newsweave.vercel.app
```

### Demo offline (sem RSS)
```bash
python scripts/seed_demo.py --with-demo-user
```
Depois complete o onboarding no frontend — o briefing usa os artigos seedados.

Variáveis: veja `.env.example` (`DATABASE_URL`, `NEXT_PUBLIC_API_URL`, `CORS_ORIGINS`, `SEED_DEMO`).

---

## 🧪 Scripts e Testes / Scripts and Testing

### Backend
```bash
cd backend
../.venv/Scripts/python -m pytest -q
```

### Frontend
```bash
cd frontend
npm run lint
npx tsc --noEmit
npm run build
```

### Fluxo ponta a ponta (API no ar)
```bash
python scripts/test_flow.py
```

### Avaliação de dedup/ranking
```bash
python scripts/run_eval.py
```

### Walkthrough de demo
Veja [`docs/DEMO_WALKTHROUGH.md`](./docs/DEMO_WALKTHROUGH.md) (3–5 min).

---

## 🛡️ Escopo, ética e limites

* **RSS-only:** sem scraping de HTML de artigo.
* **Sem LLM/ML na V1:** ranking por regras, não geração generativa.
* **Dedup pragmático:** similaridade de título; cobertura multi-fonte avançada fica para depois.
* **Postgres em produção:** SQLite `/tmp` era efêmero; `DATABASE_URL` aponta para Postgres no Vercel.
* **CORS:** allowlist explícita (localhost + domínio de produção).

---

## 🧭 Roadmap do Produto

* **Feito:** pipeline ingest → dedup → rank → briefing; quiz; seed offline; testes; deploy Vercel; histórico; fontes; demo rápido; Postgres; CI; refresh; **painel `/pipeline`**; **corpus de eval**; **reasons no ranking**.
* **Próximo:** redeploy alinhado à branch; auth leve; normalização URL ainda mais agressiva; screenshot dedicado do pipeline.

---

## 💼 Valor para Portfólio / Portfolio Value

O NewsWeave demonstra:
- **Produto de dados textuais** com pipeline explicável;
- **MVP scoping** honesto (implementado vs planejado);
- **Full-stack** Next.js 16 + FastAPI + SQLAlchemy;
- **Deploy real** (Vercel Services + Postgres);
- **Qualidade** com pytest, lint, typecheck, build e CI.

### O que este projeto demonstra
- Ingestão RSS resiliente e idempotente
- Ranking determinístico personalizado (testável em pytest)
- UX de briefing (TOP 15 + radar + histórico + fontes)
- Decisões conscientes: sem LLM na V1, offline seed, Postgres em prod

### Como eu apresentaria em entrevista
1. Problema: excesso de feeds → zero síntese diária  
2. Demo: onboarding rápido → TOP 15 com scores  
3. Engenharia: abrir `ranker.py` e mostrar keywords gated + bias  
4. Qualidade: `pytest` (idempotência + `refresh=true`) e CI  
5. Trade-off: explicabilidade vs. geração LLM  

### Trade-offs principais
| Escolha | Ganho | Custo |
|---|---|---|
| Regras vs LLM | Auditável / barato | Sem resumo generativo |
| Idempotência diária | Menos ruído no DB | Precisa `refresh` após ingest |
| Sem auth | Demo imediata | `user_id` local adivinhável |
| Dedup por título | Simples | Sem clustering multi-URL |

---

## 📚 Documentação técnica

| Doc | Conteúdo |
|---|---|
| [`docs/AUDIT_REPORT.md`](./docs/AUDIT_REPORT.md) | Auditoria e nota |
| [`docs/ARCHITECTURE.md`](./docs/ARCHITECTURE.md) | Arquitetura |
| [`docs/TECHNICAL_DECISIONS.md`](./docs/TECHNICAL_DECISIONS.md) | Decisões / ADRs |
| [`docs/TESTING.md`](./docs/TESTING.md) | Testes |
| [`docs/EVALUATION.md`](./docs/EVALUATION.md) | Corpus dedup/ranking |
| [`docs/DEPLOYMENT.md`](./docs/DEPLOYMENT.md) | Vercel + local |
| [`docs/DEMO_WALKTHROUGH.md`](./docs/DEMO_WALKTHROUGH.md) | Roteiro 3–5 min |
| [`docs/PORTFOLIO_HANDOFF.md`](./docs/PORTFOLIO_HANDOFF.md) | Handoff S-tier |
| [`docs/HANDOFF.md`](./docs/HANDOFF.md) | Handoff quality pass |
| [`CHANGELOG.md`](./CHANGELOG.md) | Release notes |

---

## 🖼️ GitHub Social Preview

Imagem disponível em:
```txt
assets/social-preview.png
```
*Recomendado: 1280×640, &lt;1MB. Upload em Repository Settings → Social Preview.*

---

## 🔖 GitHub Repository Metadata

### About sugerido
```txt
Personalized news curation: RSS ingest, dedup, rule-based ranking and a clear daily briefing. FastAPI + Next.js.
```

### Topics sugeridos
```txt
news-curation
personalized-briefing
rss
fastapi
nextjs
typescript
python
sqlalchemy
ranking
data-pipeline
portfolio-project
vercel
```

---

## 👤 Autor / Author

Desenvolvido por **Felipe Alirio Baruja**.

- **Portfolio:** [barujafe.vercel.app](https://barujafe.vercel.app/)
- **Live Demo:** [newsweave.vercel.app](https://newsweave.vercel.app)
- **GitHub:** [@BarujaFe1](https://github.com/BarujaFe1)
- **LinkedIn:** [Gustavo Felipe Alirio Baruja](https://www.linkedin.com/in/barujafe/)

---

## 📄 Licença / License

MIT License. Copyright (c) 2026 Felipe Alirio Baruja.  
Ver arquivo [`LICENSE`](./LICENSE).
