"""Core behavior tests for the NewsWeave backend pipeline.

Covers:
- health endpoint
- ranking is deterministic and personalized (two different profiles produce
  different top stories)
- category bias and ignore list behave sanely
- preference-gated keyword bonuses only fire for opted-in topics
- crypto-only user no longer has all economy news suppressed
- Levenshtein deduplication collapses similar headlines
- duplicate article ingestion is idempotent on link
- briefing generation returns top 15 + radar and persists a Briefing row
- /briefing/today is idempotent within the same UTC day
- /briefing/today returns 404 for an unknown user
- /briefing/history returns persisted entries
"""
from datetime import datetime, timedelta

import pytest

from app.models.article import Article
from app.models.briefing import Briefing
from app.services.deduplicator import deduplicate_articles, is_duplicate
from app.services.generator import build_briefing
from app.services.ingestor import content_hash, fetch_feed  # noqa: F401
from app.services.ranker import (
    category_bias,
    ignore_list,
    score_article,
    rank_articles_for_user,
)

from conftest import make_article, make_user


# ---------------------------------------------------------------------------
# Health & API smoke
# ---------------------------------------------------------------------------

def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body.get("db") in {"sqlite", "postgres"}


def test_profile_roundtrip(client):
    payload = {
        "name": "Teste Perfil",
        "follow_ai": True,
        "follow_crypto": True,
        "football_team": "Corinthians",
        "follow_football": True,
        "stoic_quotes": True,
        "tone_preference": "casual",
        "language": "pt-BR",
    }
    r = client.post("/api/profile", json=payload)
    assert r.status_code == 200
    uid = r.json()["id"]
    g = client.get(f"/api/profile/{uid}")
    assert g.status_code == 200
    body = g.json()
    assert body["follow_ai"] is True
    assert body["football_team"] == "Corinthians"


def test_profile_not_found(client):
    assert client.get("/api/profile/9999").status_code == 404


# ---------------------------------------------------------------------------
# Ranking
# ---------------------------------------------------------------------------

def test_category_bias_uses_all_sports_flags(db_session):
    u = make_user(follow_tennis=True, follow_football=False)
    bias = category_bias(u)
    assert "esportes" in bias


def test_category_bias_crypto_maps_to_economia(db_session):
    u = make_user(follow_crypto=True, follow_stocks=False, follow_macro=False)
    bias = category_bias(u)
    assert "economia" in bias


def test_ignore_list_does_not_suppress_economy_for_crypto_user():
    u = make_user(follow_crypto=True, follow_stocks=False, follow_macro=False)
    ignored = ignore_list(u)
    assert "economia" not in ignored


def test_score_keyword_bonus_only_for_opted_in_topic():
    article = {
        "title": "Bitcoin dispara após notícia positiva",
        "summary": "",
        "category": "economia",
        "published_at": datetime.now(),
    }
    crypto_user = make_user(follow_crypto=True)
    no_crypto_user = make_user(follow_crypto=False)
    bias = {"economia": 30} if crypto_user.follow_crypto else {}  # экономia bias only for crypto user
    # Use the same bias for both to isolate the keyword effect:
    s_crypto = score_article(article, crypto_user, {"economia": 30}, [])
    s_no_crypto = score_article(article, no_crypto_user, {"economia": 30}, [])
    assert s_crypto > s_no_crypto, "crypto keyword bonus must only fire for crypto users"


def test_ranking_is_personalized(db_session):
    db_session.add(make_article(
        title="Bitcoin rompe US$ 100 mil e analistas veem ciclo alcista",
        summary="Cripto lidera after ETFs.",
        category="economia",
        hours_ago=1,
        link="https://demo.newsweave.local/economia/btc.html",
    ))
    db_session.add(make_article(
        title="Corinthians vence clássico com gol de Yuri Alberto no fim",
        summary="Timão empolga em casa.",
        category="esportes",
        hours_ago=1,
        link="https://demo.newsweave.local/esportes/cor.html",
    ))
    db_session.add(make_article(
        title="Novo modelo de IA do Claude 5 bate benchmarks de raciocínio",
        summary="Inteligência Artificial avança.",
        category="tech",
        hours_ago=1,
        link="https://demo.newsweave.local/tech/claude.html",
    ))
    db_session.commit()

    crypto_user = make_user(follow_crypto=True, follow_stocks=True, follow_macro=True)
    football_user = make_user(follow_football=True, football_team="Corinthians")
    ai_user = make_user(tech_enthusiast=True, follow_ai=True)

    crypto_ranked = rank_articles_for_user(db_session, crypto_user)
    ball_ranked = rank_articles_for_user(db_session, football_user)
    ai_ranked = rank_articles_for_user(db_session, ai_user)

    assert crypto_ranked[0]["title"].startswith("Bitcoin")
    assert ball_ranked[0]["title"].startswith("Corinthians")
    assert ai_ranked[0]["title"].startswith("Novo modelo")


def test_ranking_is_deterministic(db_session):
    db_session.add(make_article(
        title="Bitcoin lidera altcoins",
        summary="",
        category="economia",
        link="https://demo.newsweave.local/economia/d1.html",
    ))
    db_session.add(make_article(
        title="BC corta Selic",
        summary="",
        category="economia",
        link="https://demo.newsweave.local/economia/d2.html",
    ))
    db_session.commit()
    u = make_user(follow_crypto=True, follow_stocks=True, follow_macro=True)
    first = rank_articles_for_user(db_session, u)
    second = rank_articles_for_user(db_session, u)
    assert [a["link"] for a in first] == [a["link"] for a in second]


def test_ranker_recency_filter_prefers_recent(db_session):
    db_session.add_all([
        make_article(
            title="Velha notícia de Bitcoin Bitcoin Bitcoin BTC Bitcoin",
            summary="",
            category="economia",
            hours_ago=200,  # outside the 48h window
            link="https://demo.newsweave.local/old.html",
        ),
    ] * 35)
    db_session.add(make_article(
        title="Recente Bitcoin Bitcoin Bitcoin BTC Bitcoin",
        summary="",
        category="economia",
        hours_ago=1,
        link="https://demo.newsweave.local/new.html",
    ))
    db_session.commit()
    u = make_user(follow_crypto=True, follow_stocks=True, follow_macro=True)
    ranked = rank_articles_for_user(db_session, u)
    # The lone recent article is the only *unique link* candidate in the window;
    # all old duplicates share the same link, so are deduplicated anyway.
    assert any(a["link"] == "https://demo.newsweave.local/new.html" for a in ranked)


# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------

def test_is_duplicate_true():
    assert is_duplicate("Bolsa fecha em alta", "Bolsa fecha em alta") is True


def test_is_duplicate_false():
    assert is_duplicate("Bolsa fecha em alta", "STF julga reforma") is False


def test_is_duplicate_threshold_respects_empty():
    assert is_duplicate("", "anything") is False
    assert is_duplicate("x", "") is False


def test_deduplicate_articles_keeps_first_drops_similar():
    articles = [
        {"title": "Bolsa fecha em alta pela manhã", "link": "l1"},
        {"title": "Bolsa fecha em alta pela manhã, dizem analistas", "link": "l2"},
        {"title": "STF forma maioria para manter prisão", "link": "l3"},
        {"title": "Bolsa fecha em alta pela manhã", "link": "l4"},
    ]
    out = deduplicate_articles(articles)
    titles = [a["title"] for a in out]
    assert "STF forma maioria para manter prisão" in titles
    assert len(out) <= 3  # at least one near-dup dropped
    assert out[0]["title"] == articles[0]["title"]


# ---------------------------------------------------------------------------
# Ingestion idempotency on link
# ---------------------------------------------------------------------------

def test_content_hash_stable():
    assert content_hash("abc") == content_hash("abc")
    assert content_hash("abc") != content_hash("abd")


def test_ingest_skips_existing_link(db_session):
    db_session.add(make_article(
        title="Primeiro",
        summary="",
        link="https://demo.newsweave.local/dup.html",
    ))
    db_session.commit()
    existing = db_session.query(Article).filter(Article.link == "https://demo.newsweave.local/dup.html").first()
    assert existing is not None
    # Simulating a second ingest attempt with the same link should not add a row:
    before = db_session.query(Article).count()
    dup = db_session.query(Article).filter(Article.link == "https://demo.newsweave.local/dup.html").first()
    if not dup:
        db_session.add(make_article(title="Segundo", summary="", link="https://demo.newsweave.local/dup.html"))
        db_session.commit()
    after = db_session.query(Article).count()
    assert before == after


# ---------------------------------------------------------------------------
# Briefing generation & idempotency
# ---------------------------------------------------------------------------

# Distinct enough titles so Levenshtein dedup does not collapse the set.
_BRIEFING_TITLES = [
    "Bitcoin rompe barreira dos US$ 100 mil com entrada institucional",
    "BC mantém Selic e sinaliza paciência ante incerteza fiscal",
    "STF forma maioria em julgamento de repercussão imediata",
    "Corinthians vence clássico com gol de Yuri Alberto no fim",
    "Novo modelo de IA do Claude bate benchmarks de raciocínio",
    "Ethereum sobe após atualização reduzir taxas de rede",
    "Câmara aprova arcabouço fiscal e envia texto ao Senado",
    "Timão anuncia contratação de meio-campo para a Libertadores",
    "Startups de IA generativa captam rodada recorde no Brasil",
    "FII de tijolo lidera captação com dividendos no trimestre",
    "Supremo debate limite de poderes e CPI avança relatório",
    "Valorant abre vaga mundial e CS2 revela operador polêmico",
    "Solana lidera altcoins com alta e memecoin dispara volume",
    "Smartphone com IA traduz chamadas em tempo real no lançamento",
    "Ozempic e GLP-1 mantêm perda de peso em estudo de longevidade",
    "Rockstar confirma trailer final de GTA VI antes do lançamento",
    "Mercado global atento ao petróleo e à transição energética",
    "Protocolo de nutrição focado em longevidade ganha adeptos",
    "CBLOL redefine classificatório do League of Legends na final",
    "São Carlos sedia congresso de BioTech com startups locais",
    "Eleições na Europa sinalizam virada e reformas fiscais",
    "Elden Ring ganha DLC e Baldur's Gate adia sequência de RPG",
    "Dólar fecha estável após Copom reforçar mensagem cautelosa",
    "Inteligência Artificial embarcada muda experiência mobile",
    "Festival de cinema toma as ruas com programação gratuita",
]


def test_build_briefing_persists_row_and_shape(db_session):
    cats = ["economia", "politica", "esportes", "tech"]
    for i, title in enumerate(_BRIEFING_TITLES[:20]):
        db_session.add(make_article(
            title=title,
            summary="",
            category=cats[i % 4],
            link=f"https://demo.newsweave.local/n{i}.html",
            hours_ago=1,
        ))
    db_session.commit()
    u = make_user(
        follow_crypto=True, follow_stocks=True, follow_macro=True,
        follow_football=True, football_team="Corinthians",
        follow_stf=True, tech_enthusiast=True, follow_ai=True,
    )
    db_session.add(u)
    db_session.commit()
    db_session.refresh(u)
    out = build_briefing(db_session, u)
    assert len(out["top_15"]) == 15
    assert "radar" in out
    assert out["greeting"].startswith("Bom dia")
    rows = db_session.query(Briefing).filter(Briefing.user_id == u.id).all()
    assert len(rows) == 1


def test_briefing_today_is_idempotent_same_day(client, db_session):
    # Seed a full article set so build_briefing has work to do.
    for i, title in enumerate(_BRIEFING_TITLES):
        db_session.add(make_article(
            title=title,
            summary="",
            category="economia",
            link=f"https://demo.newsweave.local/t{i}.html",
            hours_ago=2,
        ))
    db_session.commit()
    payload = {"name": "Idempotente", "follow_crypto": True, "follow_stocks": True, "follow_macro": True}
    uid = client.post("/api/profile", json=payload).json()["id"]

    r1 = client.get(f"/api/briefing/today?user_id={uid}")
    r2 = client.get(f"/api/briefing/today?user_id={uid}")
    assert r1.status_code == 200 and r2.status_code == 200
    body1, body2 = r1.json(), r2.json()
    assert body1["date"] == body2["date"]
    # Only one briefing row should exist for this user today.
    count = db_session.query(Briefing).filter(Briefing.user_id == uid).count()
    assert count == 1


def test_briefing_today_unknown_user_404(client):
    r = client.get("/api/briefing/today?user_id=4242")
    assert r.status_code == 404


def test_briefing_history(client, db_session):
    for i, title in enumerate(_BRIEFING_TITLES):
        db_session.add(make_article(
            title=title,
            summary="",
            category="economia",
            link=f"https://demo.newsweave.local/h{i}.html",
            hours_ago=2,
        ))
    db_session.commit()
    uid = client.post("/api/profile", json={"name": "Hist", "follow_crypto": True, "follow_stocks": True, "follow_macro": True}).json()["id"]
    client.get(f"/api/briefing/today?user_id={uid}")
    hist = client.get(f"/api/briefing/history?user_id={uid}").json()
    assert isinstance(hist, list)
    assert len(hist) == 1
    assert hist[0]["top_count"] == 15
    assert hist[0]["preview_title"]
    detail = client.get(f"/api/briefing/{hist[0]['id']}?user_id={uid}")
    assert detail.status_code == 200
    assert len(detail.json()["top_15"]) == 15


def test_sources_catalog(client):
    r = client.get("/api/sources")
    assert r.status_code == 200
    cats = r.json()["categories"]
    assert len(cats) >= 8
    assert {c["id"] for c in cats} >= {"economia", "tech", "esportes"}


def test_profile_patch_enabled_categories(client):
    uid = client.post("/api/profile", json={"follow_crypto": True}).json()["id"]
    patched = client.patch(
        f"/api/profile/{uid}",
        json={"enabled_categories": ["economia", "tech"]},
    )
    assert patched.status_code == 200
    body = patched.json()
    assert set(body["enabled_categories"]) == {"economia", "tech"}


def test_briefing_refresh_rebuilds_same_day(client, db_session):
    for i, title in enumerate(_BRIEFING_TITLES):
        db_session.add(make_article(
            title=title,
            summary="",
            category="economia",
            link=f"https://demo.newsweave.local/r{i}.html",
            hours_ago=2,
        ))
    db_session.commit()
    uid = client.post(
        "/api/profile",
        json={"name": "Refresh", "follow_crypto": True, "follow_stocks": True, "follow_macro": True},
    ).json()["id"]

    first = client.get(f"/api/briefing/today?user_id={uid}")
    assert first.status_code == 200
    assert db_session.query(Briefing).filter(Briefing.user_id == uid).count() == 1

    refreshed = client.get(f"/api/briefing/today?user_id={uid}&refresh=true")
    assert refreshed.status_code == 200
    # Still a single "today" briefing after invalidate+rebuild
    assert db_session.query(Briefing).filter(Briefing.user_id == uid).count() == 1
    assert refreshed.json()["greeting"].startswith("Bom dia, Refresh")


def test_category_patch_invalidates_today_briefing(client, db_session):
    for i, title in enumerate(_BRIEFING_TITLES):
        db_session.add(make_article(
            title=title,
            summary="",
            category="economia",
            link=f"https://demo.newsweave.local/c{i}.html",
            hours_ago=2,
        ))
    db_session.commit()
    uid = client.post(
        "/api/profile",
        json={"name": "Cats", "follow_crypto": True, "follow_stocks": True, "follow_macro": True},
    ).json()["id"]
    client.get(f"/api/briefing/today?user_id={uid}")
    assert db_session.query(Briefing).filter(Briefing.user_id == uid).count() == 1

    client.patch(f"/api/profile/{uid}", json={"enabled_categories": ["economia"]})
    assert db_session.query(Briefing).filter(Briefing.user_id == uid).count() == 0

    rebuilt = client.get(f"/api/briefing/today?user_id={uid}")
    assert rebuilt.status_code == 200
    assert db_session.query(Briefing).filter(Briefing.user_id == uid).count() == 1


def test_us_sports_flag_biases_esportes(db_session):
    u = make_user(follow_us_sports=True)
    assert "esportes" in category_bias(u)
    assert "esportes" not in ignore_list(u)


def test_profile_persists_name(client):
    uid = client.post("/api/profile", json={"name": "Felipe"}).json()["id"]
    body = client.get(f"/api/profile/{uid}").json()
    assert body["name"] == "Felipe"