#!/usr/bin/env python3
"""Create or open a QA feature folder under specs/."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    feature_root_dir,
    next_sequential_prefix,
    relativize_to_repo,
    repo_root,
    safe_feature_folder_name,
    utc_now_iso,
)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return s[:48] or "feature"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", help="Work item key e.g. PROJ-123")
    parser.add_argument("--name", help="Short name when no ticket")
    parser.add_argument("--domain", default="general")
    args = parser.parse_args()

    root = repo_root()
    feature_root = feature_root_dir(root)

    try:
        if args.ticket:
            folder_name = safe_feature_folder_name(args.ticket)
        else:
            prefix = next_sequential_prefix(feature_root)
            folder_name = f"{prefix}-{slugify(args.name or 'feature')}"
    except ValueError as err:
        print(json.dumps({"error": str(err)}), file=sys.stderr)
        return 1

    feature_dir = (feature_root / folder_name).resolve()
    feature_dir.mkdir(parents=True, exist_ok=True)

    spec_src = root / ".specify/templates/qa-feature-spec-template.md"
    spec_dst = feature_dir / "spec.md"
    if spec_src.is_file() and not spec_dst.exists():
        spec_dst.write_text(spec_src.read_text(encoding="utf-8"), encoding="utf-8")

    meta = {
        "workflow": "universal-qa",
        "domain": args.domain,
        "feature_dir": relativize_to_repo(root, feature_dir),
        "work_item_key": args.ticket or "",
        "created_at": utc_now_iso(),
        "updated_at": utc_now_iso(),
    }
    (feature_dir / "feature.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )
    (root / ".specify" / "feature.json").write_text(
        json.dumps({"feature_dir": meta["feature_dir"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    for sub in (
        "preflight",
        "sources",
        "checklists",
        "test-cases",
        "traceability",
        "design",
        "execution",
        "evidence",
        "analysis",
        "signoff",
    ):
        (feature_dir / sub).mkdir(exist_ok=True)

    intake_flag = feature_dir / "checklists" / "intake-complete.json"
    if not intake_flag.exists():
        intake_flag.write_text(
            json.dumps({"complete": False, "reason": "template spec only"}, indent=2) + "\n",
            encoding="utf-8",
        )

    print(json.dumps({"FEATURE_DIR": str(feature_dir), "feature_json": meta}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())