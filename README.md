<div align="center">
  <img src="./icon.png" alt="NewsWeave Logo" width="120" height="120" />

  <h1>NewsWeave</h1>

  <p><strong>Curadoria de notícias: RSS, dedupe, ranking por regras e briefing diário.</strong></p>
  <p><strong>Personalized news curation: RSS ingest, dedupe, rule-based ranking and a daily briefing.</strong></p>

  <p>
    <a href="#pt-br">PT-BR</a>
     · 
    <a href="#english">English</a>
     · 
    <a href="#live-demo">Live Demo</a>
     · 
    <a href="#stack">Stack</a>
     · 
    <a href="#architecture">Architecture</a>
     · 
    <a href="#quick-start">Quick Start</a>
     · 
    <a href="#author">Author</a>
  </p>

  <p>
    <img alt="Next.js" src="https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white" />
    <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
    <img alt="SQLAlchemy" src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge" />
    <img alt="Status-Lab%20demo" src="https://img.shields.io/badge/Status-Lab%20demo-22C55E?style=for-the-badge" />
    <img alt="License-MIT" src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" />
  </p>

  <p>
    <a href="https://newsweave.vercel.app"><strong>Live Demo</strong></a>
     · 
    <a href="https://github.com/BarujaFe1/NewsWeave"><strong>Repo</strong></a>
     · 
    <a href="https://barujafe.vercel.app/"><strong>Portfolio</strong></a>
     · 
    <a href="https://www.linkedin.com/in/barujafe/"><strong>LinkedIn</strong></a>
  </p>
</div>


<p align="center">
  <img src="./assets/hero-cover.png" alt="NewsWeave overview" width="100%" />
</p>

> **Lab notice:** rule-based ranking and dedupe — **not** a large-language-model news agency. Offline/demo modes may use fixtures when RSS is unavailable.

---

## PT-BR

### Visão geral
O **NewsWeave** personaliza um briefing diário: ingestão RSS, deduplicação, ranking determinístico por regras e UI Next.js + API FastAPI.

### Problema
Feeds demais, notícias repetidas e zero priorização — a manhã vira scroll infinito sem briefing acionável.

### Para quem
Profissionais que querem um **briefing pessoal** a partir de fontes RSS, com regras explícitas (não caixa-preta).

### Funcionalidades
- Onboarding de preferências
- Ingestão RSS (`feedparser`) + dedupe (incl. similaridade)
- Ranking determinístico / regras
- Briefing diário, fontes e histórico
- Demo offline + deploy Vercel
- `start.bat` no Windows

### Escopo e limites (honestos)
- Não é agregador comercial com direitos de republicação irrestritos — respeite termos das fontes
- Ranking é **baseado em regras**, não LLM generativo no núcleo documentado
- Predecessor relacionado: MorningDigestMegaFeed (desktop)

---

## English

### Overview
**NewsWeave** builds a daily briefing: RSS ingest, deduplication, deterministic rule-based ranking and a Next.js + FastAPI UI/API.

### Problem
Too many feeds, duplicated stories and no prioritization — mornings become infinite scroll without an actionable briefing.

### Who it is for
Professionals who want a **personal briefing** from RSS with explicit rules (not a black box).

### Features
- Preference onboarding
- RSS ingest (`feedparser`) + dedupe (incl. similarity)
- Deterministic / rule-based ranking
- Daily briefing, sources and history
- Offline demo + Vercel deploy
- Windows `start.bat`

### Scope and honest limits
- Not a commercial republisher — respect source terms
- Ranking is **rule-based**, not an LLM core as documented
- Related predecessor: MorningDigestMegaFeed (desktop)

---

## Live Demo

| Surface | URL |
|---|---|
| **Public lab** | [https://newsweave.vercel.app](https://newsweave.vercel.app) |
| **GitHub** | see Repo badge above |

**How to try:** complete quick onboarding → open today's briefing → inspect sources/history → compare ranked items.



## Screenshots

<table>
  <tr>
    <td width="50%"><img src="./assets/screenshots/01-landing.png" alt="Landing" /><br /><sub><strong>Landing</strong></sub></td>
    <td width="50%"><img src="./assets/screenshots/02-onboarding-quick.png" alt="Onboarding" /><br /><sub><strong>Onboarding</strong></sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="./assets/screenshots/03-briefing.png" alt="Briefing" /><br /><sub><strong>Briefing</strong></sub></td>
    <td width="50%"><img src="./assets/screenshots/04-sources.png" alt="Sources" /><br /><sub><strong>Sources</strong></sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="./assets/screenshots/05-history.png" alt="History" /><br /><sub><strong>History</strong></sub></td>
    <td width="50%"><img src="./assets/hero-cover.png" alt="Hero" /><br /><sub><strong>Hero</strong></sub></td>
  </tr>
</table>



## Stack

| Layer | Technology |
|---|---|
| Web | Next.js (frontend/) |
| API | FastAPI, SQLAlchemy, feedparser, httpx, Levenshtein |
| DB | SQLite (lab) / Postgres optional per deps |

---

## Architecture

```txt
frontend/     Next.js UI
backend/      FastAPI services + models
assets/       screenshots / hero
start.bat     local launcher
```

Flow: RSS → normalize → dedupe → rank → briefing UI.

---

## Quick Start

```bash
.\start.bat
```

Or manual API + `frontend` (`npm install && npm run dev`) with `NEXT_PUBLIC_API_URL` pointing at the API.

---

## Technical decisions

- **Deterministic ranking** for debuggable curation
- **Dedupe before rank** to reduce repeated headlines
- Separate API/UI so ingest can run without the browser open

---

## Roadmap

- Richer preference controls
- Better source health monitoring
- Deeper export of briefing markdown

---

## Author

**Felipe Alirio Baruja** — data / product / full-stack portfolio.

- Portfolio: [https://barujafe.vercel.app/](https://barujafe.vercel.app/)
- GitHub: [https://github.com/BarujaFe1](https://github.com/BarujaFe1)
- LinkedIn: [https://www.linkedin.com/in/barujafe/](https://www.linkedin.com/in/barujafe/)


## License

MIT — see [`LICENSE`](./LICENSE).
