"""Evaluation harness for dedup + ranking labeled corpus."""
from __future__ import annotations

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

from app.services.deduplicator import is_duplicate, title_similarity
from app.services.ranker import category_bias, ignore_list, score_article

CORPUS_PATH = Path(__file__).with_name("corpus.json")


def load_corpus() -> dict:
    with open(CORPUS_PATH, encoding="utf-8") as f:
        return json.load(f)


def _profile(ns: dict) -> SimpleNamespace:
    defaults = {
        "follow_football": False,
        "follow_tennis": False,
        "follow_formula1": False,
        "follow_esports": False,
        "follow_us_sports": False,
        "football_team": None,
        "follow_stf": False,
        "follow_brasilia": False,
        "follow_stocks": False,
        "follow_macro": False,
        "follow_crypto": False,
        "follow_economy": False,
        "tech_enthusiast": False,
        "follow_ai": False,
        "follows_gta": False,
        "follows_lol": False,
        "follows_fps": False,
        "follows_rpg": False,
        "follow_longevity": False,
        "biohacker": False,
        "follow_local_news": False,
        "follow_biotech": False,
        "follow_reits": False,
        "enabled_categories": None,
    }
    defaults.update(ns)
    return SimpleNamespace(**defaults)


def evaluate_dedup(corpus: dict | None = None) -> dict:
    corpus = corpus or load_corpus()
    pairs = corpus["dedup_pairs"]
    tp = fp = tn = fn = 0
    details = []
    for pair in pairs:
        pred = is_duplicate(pair["title_a"], pair["title_b"])
        truth = bool(pair["should_duplicate"])
        sim = title_similarity(pair["title_a"], pair["title_b"])
        ok = pred == truth
        if truth and pred:
            tp += 1
        elif not truth and pred:
            fp += 1
        elif not truth and not pred:
            tn += 1
        else:
            fn += 1
        details.append({
            "id": pair["id"],
            "ok": ok,
            "predicted": pred,
            "expected": truth,
            "similarity": round(sim, 4),
        })
    total = max(len(pairs), 1)
    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    accuracy = (tp + tn) / total
    return {
        "pairs": len(pairs),
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "details": details,
    }


def evaluate_ranking(corpus: dict | None = None) -> dict:
    corpus = corpus or load_corpus()
    cases = corpus["ranking_cases"]
    passed = 0
    details = []
    for case in cases:
        user = _profile(case["profile"])
        bias = category_bias(user)
        ignore = ignore_list(user)
        enabled = set(case["profile"].get("enabled_categories") or [])
        scored = []
        for i, raw in enumerate(case["articles"]):
            cat = (raw.get("category") or "").lower()
            if enabled and cat and cat not in enabled:
                continue
            art = {
                "title": raw["title"],
                "summary": raw.get("summary", ""),
                "category": raw.get("category"),
                "published_at": datetime.now() - timedelta(hours=raw.get("hours_ago", 2)),
            }
            score, reasons = score_article(art, user, bias, ignore, with_reasons=True)
            scored.append({**art, "score": score, "reasons": reasons, "idx": i})
        scored.sort(key=lambda x: x["score"], reverse=True)
        titles = [a["title"] for a in scored]
        first = titles[0] if titles else ""
        ok = True
        failures = []

        for needle in case.get("expect_top_contains_any") or []:
            if not any(needle.lower() in t.lower() for t in titles[:3]):
                ok = False
                failures.append(f"top3 missing '{needle}'")

        for needle in case.get("expect_first_contains_any") or []:
            if needle.lower() not in first.lower():
                # any-of: track separately
                pass
        first_needles = case.get("expect_first_contains_any") or []
        if first_needles and not any(n.lower() in first.lower() for n in first_needles):
            ok = False
            failures.append(f"first missing any of {first_needles}")

        for needle in case.get("expect_not_first") or []:
            if needle.lower() in first.lower():
                ok = False
                failures.append(f"first unexpectedly contains '{needle}'")

        if ok:
            passed += 1
        details.append({
            "id": case["id"],
            "ok": ok,
            "failures": failures,
            "ranked_titles": titles,
            "top_reasons": scored[0]["reasons"] if scored else [],
        })
    return {
        "cases": len(cases),
        "passed": passed,
        "accuracy": round(passed / max(len(cases), 1), 4),
        "details": details,
    }


def run_all() -> dict:
    corpus = load_corpus()
    dedup = evaluate_dedup(corpus)
    ranking = evaluate_ranking(corpus)
    return {
        "corpus_version": corpus.get("version"),
        "dedup": dedup,
        "ranking": ranking,
        "ok": dedup["accuracy"] >= 0.85 and ranking["accuracy"] >= 1.0,
    }


if __name__ == "__main__":
    # Allow `python -m eval.run_eval` from backend/ with PYTHONPATH=.
    import sys

    backend_root = Path(__file__).resolve().parents[1]
    if str(backend_root) not in sys.path:
        sys.path.insert(0, str(backend_root))
    report = run_all()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["ok"] else 1)
