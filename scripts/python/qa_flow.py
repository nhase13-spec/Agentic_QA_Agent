#!/usr/bin/env python3
"""Report QA stage completion and suggest next skill."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import get_feature_paths, intake_is_complete, repo_root  # noqa: E402

# (id, skill, artifact path, done_predicate optional)
STAGES: list[tuple[str, str, str, Callable[[Path], bool] | None]] = [
    ("preflight", "uaqa-intake --only PRE", "preflight/status.json", None),
    ("spec", "uaqa-intake --only INT", "checklists/intake-complete.json", None),
    ("gaps", "uaqa-analyze", "analysis/gaps.json", None),
    ("sources", "uaqa-sources", "sources/parsed.json", None),
    ("review", "uaqa-review", "analysis/review-summary.md", None),
    ("test_plan", "uaqa-plan", "test-plan.md", None),
    ("rtm", "uaqa-plan --only RTM", "traceability/rtm.csv", None),
    ("scenarios", "uaqa-checklist", "checklists/scenarios.json", None),
    ("cases", "uaqa-checklist --only CASES", "test-cases/cases.json", None),
    ("regression", "uaqa-regression", "analysis/regression-impact.md", None),
    ("agentic", "uaqa-agentic", "test-cases/agentic-eval.json", None),
    ("execution", "uaqa-run", "execution/summary.json", None),
    ("signoff", "uaqa-signoff", "signoff/package.md", None),
    ("bridge", "uaqa-bridge", "signoff/bridge-handoff.md", None),
]


def _file_nonempty(path: Path) -> bool:
    return path.is_file() and path.stat().st_size > 0


def _intake_complete_file(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("complete") is True
    except json.JSONDecodeError:
        return False


def stage_done(feature_dir: Path, rel: str, predicate: Callable[[Path], bool] | None) -> bool:
    path = feature_dir / rel
    if rel == "checklists/intake-complete.json":
        return _intake_complete_file(path)
    if predicate:
        return predicate(path)
    return _file_nonempty(path)


def status_for(feature_dir: Path) -> list[dict]:
    rows = []
    for stage_id, skill, rel, pred in STAGES:
        rows.append(
            {
                "stage": stage_id,
                "skill": skill,
                "artifact": rel,
                "done": stage_done(feature_dir, rel, pred),
            }
        )
    return rows


def suggest(rows: list[dict]) -> str:
    for row in rows:
        if not row["done"]:
            return row["skill"]
    return "uaqa-bridge"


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
        serializable = [
            {"stage": s[0], "skill": s[1], "artifact": s[2]} for s in STAGES
        ]
        print(json.dumps(serializable, indent=2))
        return 0

    rows = status_for(feature_dir)
    payload = {
        "feature_dir": str(feature_dir),
        "stages": rows,
        "suggested_skill": suggest(rows),
        "spec_intake_complete": intake_is_complete(fp),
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