#!/usr/bin/env python3
"""Validate JSON artifacts against .specify/contracts/*.schema.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import get_feature_paths, repo_root  # noqa: E402

ARTIFACT_MAP = {
    "preflight/status.json": "preflight-status.schema.json",
    "checklists/scenarios.json": "scenarios.schema.json",
    "execution/summary.json": "execution-summary.schema.json",
    "analysis/gaps.json": "gaps.schema.json",
    "analysis/risks.json": "risks.schema.json",
    "test-cases/cases.json": "cases.schema.json",
    "test-cases/agentic-eval.json": "agentic-eval.schema.json",
    "kickoff.json": "kickoff.schema.json",
    "evidence/ledger.json": "evidence-ledger.schema.json",
    "checklists/intake-complete.json": "intake-complete.schema.json",
}


def load_schema(root: Path, name: str) -> dict:
    path = root / ".specify" / "contracts" / name
    return json.loads(path.read_text(encoding="utf-8"))


def validate_file(schema: dict, data: dict) -> list[str]:
    try:
        import jsonschema
    except ImportError as exc:  # pragma: no cover
        raise SystemExit(
            "jsonschema is required. Run: pip install -r scripts/python/requirements.txt"
        ) from exc
    validator = jsonschema.Draft202012Validator(schema)
    return [f"{'.'.join(str(x) for x in err.absolute_path)}: {err.message}" for err in validator.iter_errors(data)]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--feature-dir", default="")
    parser.add_argument("--strict", action="store_true", help="Fail if expected files missing")
    args = parser.parse_args()

    root = repo_root()
    fp = get_feature_paths(root)
    feature_dir = Path(args.feature_dir) if args.feature_dir else fp.feature_dir
    contracts = root / ".specify" / "contracts"

    errors: list[str] = []
    validated = 0
    missing = 0

    for rel, schema_name in ARTIFACT_MAP.items():
        path = feature_dir / rel
        schema_path = contracts / schema_name
        if not path.is_file():
            if args.strict:
                errors.append(f"missing: {rel}")
                missing += 1
            continue
        if not schema_path.is_file():
            errors.append(f"no schema file: {schema_name}")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as err:
            errors.append(f"{rel}: invalid JSON ({err})")
            continue
        schema = load_schema(root, schema_name)
        for msg in validate_file(schema, data):
            errors.append(f"{rel}: {msg}")
        validated += 1

    result = {"feature_dir": str(feature_dir), "validated": validated, "missing": missing, "errors": errors}
    print(json.dumps(result, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())