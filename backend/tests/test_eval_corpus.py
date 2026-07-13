"""Regression tests driven by the labeled eval corpus."""
from eval.run_eval import evaluate_dedup, evaluate_ranking, run_all


def test_dedup_corpus_meets_quality_bar():
    result = evaluate_dedup()
    assert result["pairs"] >= 6
    assert result["accuracy"] >= 0.85
    assert result["fp"] == 0


def test_ranking_corpus_all_cases_pass():
    result = evaluate_ranking()
    assert result["cases"] >= 3
    assert result["passed"] == result["cases"]
    failed = [d for d in result["details"] if not d["ok"]]
    assert failed == []


def test_run_all_report_ok():
    report = run_all()
    assert report["ok"] is True
    assert report["dedup"]["precision"] >= 0.8
