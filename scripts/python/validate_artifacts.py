#!/usr/bin/env python3
"""Validate JSON artifacts against .specify/contracts/*.schema.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import get_feature_paths, repo_root  # noqa: E402
from consistency import check_feature  # noqa: E402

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
    "execution/agentic/results.json": "agentic-results.schema.json",
}

# Optional workflow phases: --strict does not require these. The agentic results file is
# required only when agentic-eval.json exists (checked explicitly below).
OPTIONAL_FOR_STRICT = {"test-cases/agentic-eval.json", "execution/agentic/results.json"}
# Non-JSON files that --strict also requires.
STRICT_EXTRA_FILES = ["traceability/rtm.csv"]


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
    parser.add_argument("--strict", action="store_true", help="Fail if expected files missing (optional phases excluded)")
    parser.add_argument("--schema-only", action="store_true", help="Skip cross-artifact consistency checks")
    parser.add_argument("--warnings-as-errors", action="store_true", help="Exit non-zero when warnings exist")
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
            if args.strict and rel not in OPTIONAL_FOR_STRICT:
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

    # Per-eval sample files: execution/agentic/<eval>-samples.json
    samples_schema = contracts / "agentic-samples.schema.json"
    for path in sorted((feature_dir / "execution" / "agentic").glob("*-samples.json")):
        rel = path.relative_to(feature_dir).as_posix()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as err:
            errors.append(f"{rel}: invalid JSON ({err})")
            continue
        for msg in validate_file(load_schema(root, samples_schema.name), data):
            errors.append(f"{rel}: {msg}")
        validated += 1

    if args.strict:
        for rel in STRICT_EXTRA_FILES:
            if not (feature_dir / rel).is_file():
                errors.append(f"missing: {rel}")
                missing += 1
        if (feature_dir / "test-cases/agentic-eval.json").is_file() and not (
            feature_dir / "execution/agentic/results.json"
        ).is_file():
            errors.append(
                "missing: execution/agentic/results.json (required when test-cases/agentic-eval.json exists)"
            )
            missing += 1

    warnings: list[str] = []
    checks = 0
    if not args.schema_only:
        report = check_feature(feature_dir)
        errors.extend(report.errors)
        warnings.extend(report.warnings)
        checks = report.checks

    result = {
        "feature_dir": str(feature_dir),
        "validated": validated,
        "missing": missing,
        "consistency_checks": checks,
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(result, indent=2))
    return 1 if errors or (args.warnings_as_errors and warnings) else 0


if __name__ == "__main__":
    raise SystemExit(main())