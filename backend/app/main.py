import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import SessionLocal, ensure_schema, IS_SQLITE
from app.routers import profile, ingest, briefing, sources, pipeline
from app.models.ingest_run import IngestRun  # noqa: F401 — register metadata
from app.models.article import Article  # noqa: F401
from app.models.briefing import Briefing  # noqa: F401
from app.models.user import User  # noqa: F401


def _cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "").strip()
    if raw:
        return [o.strip() for o in raw.split(",") if o.strip()]

    origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://newsweave.vercel.app",
        "https://newsweave-barujafe1s-projects.vercel.app",
    ]
    vercel_url = os.getenv("VERCEL_URL")
    if vercel_url:
        origins.append(f"https://{vercel_url}")
    return origins


def _ensure_demo_seed() -> None:
    """Seed a deterministic article set when the DB is empty.

    On Vercel + SQLite (/tmp) this runs every cold start. On Postgres it runs
    only once (when the table is empty), which is what we want for the public demo.
    Set SEED_DEMO=0 to disable.
    """
    if os.getenv("SEED_DEMO", "1") == "0":
        return
    if not os.getenv("VERCEL") and not os.getenv("SEED_DEMO_FORCE"):
        # Local runs use scripts/seed_demo.py explicitly.
        return

    from datetime import datetime, timedelta
    import hashlib

    from app.models.article import Article

    db = SessionLocal()
    try:
        if db.query(Article).count() > 0:
            return

        demo = [
            ("economia", "InfoMoney (DEMO)", "Bitcoin rompe barreira dos US$ 100 mil com entrada de fundos institucionais", "A capitalização do mercado de cripto atingiu novo recorde após a aprovação de ETFs spot.", 2),
            ("economia", "Bloomberg Linea (DEMO)", "BC mantém Selic em 10,75% e sinaliza paciência ante incerteza fiscal", "Copom reforça que próximo passo depende de expectativas de inflação e câmbio.", 5),
            ("politica", "CNN Brasil (DEMO)", "STF forma maioria para manter prisão de investigado por golpe", "Os ministros encerram o julgamento nesta semana.", 3),
            ("politica", "O Antagonista (DEMO)", "Supremo debate limite de poderes e CPI avança em relatório", "A tensão entre Poderes domina a pauta de Brasília.", 8),
            ("tech", "Canaltech (DEMO)", "Nova geração de modelos de IA chega: GPT e Claude disputam liderança", "Benchmarks de machine learning mostram saltos em matemática e programação.", 1),
            ("tech", "Olhar Digital (DEMO)", "Inteligência Artificial embarcada transforma a experiência em smartphones", "Fabricantes apostam em IA on-device para privacidade e latência.", 6),
            ("games", "IGN Brasil (DEMO)", "Rockstar confirma trailer final de GTA VI antes do lançamento de 2026", "GTA 6 lidera wishlists globais.", 2),
            ("games", "GameSpot (DEMO)", "CBLOL: final aposta em LoL redefine o classificatório do League of Legends", "Times prometem alta para fase final.", 7),
            ("esportes", "GE Globo (DEMO)", "Corinthians vence clássico e Yuri Alberto balança as redes no fim", "O time entra na zona da Libertadores com a vitória em casa.", 4),
            ("esportes", "UOL Esporte (DEMO)", "Tenista brasileiro João Fonseca avança e Fórmula 1 confirma GP", "Brasil reúne boas notícias no tênis e na categoria.", 12),
            ("mundo", "BBC Brasil (DEMO)", "Conferência global discute regulação de IA e segurança digital", "Países redigem marco sobre modelos de IA.", 5),
            ("saude", "Veja Saúde (DEMO)", "Ozempic e GLP-1 mantêm peso em longo prazo, aponta estudo de longevidade", "A perda sustentada anima o nicho de biohacking.", 6),
            ("saude", "UOL VivaBem (DEMO)", "Rotina de biohacking: sono, cronobiologia e suplementação", "Especialistas listam hábitos para performance.", 14),
            ("local_sp", "São Carlos Agora (DEMO)", "São Carlos sedia congresso de BioTech com startups e universidades", "Cidade aposta no setor de saúde e longevidade.", 10),
            ("economia", "Investing.com (DEMO)", "FII de tijolo: dividendos rendem 0,9% no mês e setor aquece", "Fundos Imobiliários ligados a galpões logísticos lideram captação.", 16),
            ("tech", "Tecnoblog (DEMO)", "Startups de IA generativa captam rodada recorde no Brasil", "Ecossistema de venture capital acelera.", 11),
            ("games", "IGN Brasil (DEMO)", "Valorant abre vaga para torneio mundial e CS2 revela operador", "Counter-Strike prepara major.", 18),
            ("esportes", "GE Globo (DEMO)", "Mosqueto: contratação do meio-campo anima torcida do Corinthians", "Garro vem para completar o passe em transições.", 20),
            ("mundo", "Reuters (DEMO)", "Mercado global atento ao petróleo e à transição energética", "Cúpula debate metas de emissões.", 22),
            ("politica", "Folha Poder (DEMO)", "Câmara aprova arcabouço fiscal e envia para análise do Senado", "A regra de gastos cola faixa de convergência.", 24),
            ("economia", "InfoMoney (DEMO)", "Solana lidera altcoins com alta de 30% e memecoin dispara volume", "Narrativa degen volta a movimentar o mercado.", 9),
            ("tech", "Canaltech (DEMO)", "Quebra-cabeça de chips: escalada da IA pressiona semicondutores", "GPU de última geração lidera encomendas.", 13),
            ("games", "GameSpot (DEMO)", "Elden Ring ganha DLC e Baldur's Gate 3 adia sequência de RPG", "World-building premiado retorna ao hype.", 17),
            ("saude", "Saúde Abril (DEMO)", "Exercício físico e circadiano: cronobiologia melhora o sono", "Pesquisadores afirmam que o bom treinamento ajuda a insônia.", 26),
            ("local_sp", "São Carlos Agora (DEMO)", "Cultura pop toma as ruas de São Carlos com mostra de cinema", "Festival tem programação gratuita.", 28),
            ("economia", "Bloomberg Linea (DEMO)", "Ethereum ganha 12% após atualização reduzir taxas de rede", "O hard fork melhora a escalabilidade da camada 2.", 15),
            ("tech", "Olhar Digital (DEMO)", "Review: smartphone com IA traduz chamadas em tempo real", "Dispositivo aposta em inteligência artificial offline.", 19),
            ("esportes", "UOL Esporte (DEMO)", "Futebol: janela abre com times rivais em fase de ajuste", "Mercado da bola ainda cauteloso.", 30),
            ("mundo", "BBC Brasil (DEMO)", "Eleições na Europa sinalizam virada e reformas fiscais", "Bloco prepara revisão de política industrial.", 21),
            ("saude", "Veja Saúde (DEMO)", "Protocolo de nutrição focado em longevidade ganha adeptos", "Dieta flexitariana associada a menor risco cardiometabólico.", 27),
            ("politica", "CNN Brasil (DEMO)", "Congresso discute marco fiscal e mercado mantém cautela", "Analistas acompanham o impacto no câmbio.", 23),
        ]

        for category, source, title, summary, hours_ago in demo:
            text = title + summary[:200]
            db.add(Article(
                title=title,
                link=f"https://demo.newsweave.local/{hashlib.md5(title.encode()).hexdigest()[:10]}.html",
                source=source,
                summary=summary,
                category=category,
                published_at=datetime.now() - timedelta(hours=hours_ago),
                content_hash=hashlib.md5(text.encode()).hexdigest()[:16],
            ))
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_schema()
    _ensure_demo_seed()
    yield


app = FastAPI(title="NewsWeave API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profile.router, prefix="/api", tags=["profile"])
app.include_router(ingest.router, prefix="/api", tags=["ingest"])
app.include_router(briefing.router, prefix="/api", tags=["briefing"])
app.include_router(sources.router, prefix="/api", tags=["sources"])
app.include_router(pipeline.router, prefix="/api", tags=["pipeline"])


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "db": "sqlite" if IS_SQLITE else "postgres",
        "service": "newsweave-api",
        "version": "1.1.0",
    }
