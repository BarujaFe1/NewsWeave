#!/usr/bin/env python3
"""Run labeled corpus evaluation from the repo root."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

from eval.run_eval import run_all  # noqa: E402
import json  # noqa: E402

if __name__ == "__main__":
    report = run_all()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["ok"] else 1)
