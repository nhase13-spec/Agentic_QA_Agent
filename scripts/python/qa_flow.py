#!/usr/bin/env python3
"""Report QA stage completion and suggest next skill."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import get_feature_paths, repo_root  # noqa: E402

STAGES = [
    ("preflight", "uaqa-intake --only PRE", "preflight/status.json"),
    ("spec", "uaqa-intake --only INT", "spec.md"),
    ("gaps", "uaqa-analyze", "analysis/gaps.json"),
    ("sources", "uaqa-sources", "sources/parsed.json"),
    ("review", "uaqa-review", "analysis/review-summary.md"),
    ("test_plan", "uaqa-plan", "test-plan.md"),
    ("rtm", "uaqa-plan --only RTM", "traceability/rtm.csv"),
    ("scenarios", "uaqa-checklist", "checklists/scenarios.json"),
    ("cases", "uaqa-checklist --only CASES", "test-cases/cases.json"),
    ("regression", "uaqa-regression", "analysis/regression-impact.md"),
    ("agentic", "uaqa-agentic", "test-cases/agentic-eval.json"),
    ("execution", "uaqa-run", "execution/summary.json"),
    ("signoff", "uaqa-signoff", "signoff/package.md"),
    ("bridge", "uaqa-bridge", "signoff/bridge-handoff.md"),
]


def status_for(feature_dir: Path) -> list[dict]:
    rows = []
    for stage_id, skill, rel in STAGES:
        path = feature_dir / rel
        rows.append(
            {
                "stage": stage_id,
                "skill": skill,
                "artifact": rel,
                "done": path.is_file() and path.stat().st_size > 0,
            }
        )
    return rows


def suggest(rows: list[dict]) -> str:
    for row in rows:
        if not row["done"]:
            return row["skill"]
    return "uaqa-signoff"


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("next")
    n.add_argument("--feature-dir", default="")
    n.add_argument("--json", action="store_true")
    sub.add_parser("list-stages")
    args = parser.parse_args()

    root = repo_root()
    fp = get_feature_paths(root)
    feature_dir = Path(args.feature_dir) if getattr(args, "feature_dir", None) else fp.feature_dir

    if args.cmd == "list-stages":
        print(json.dumps(STAGES, indent=2))
        return 0

    rows = status_for(feature_dir)
    payload = {
        "feature_dir": str(feature_dir),
        "stages": rows,
        "suggested_skill": suggest(rows),
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Feature: {feature_dir}")
        print(f"Suggested next: /{payload['suggested_skill']}")
        for r in rows:
            mark = "done" if r["done"] else "pending"
            print(f"  [{mark}] {r['stage']}: {r['artifact']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())