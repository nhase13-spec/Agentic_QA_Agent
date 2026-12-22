#!/usr/bin/env python3
"""Prerequisite and path resolution for UAQA workflows."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FeaturePaths, get_feature_paths, repo_root  # noqa: E402


def main(argv: list[str]) -> int:
    paths_only = "--paths-only" in argv
    json_mode = "--json" in argv
    root = repo_root()
    fp = get_feature_paths(root)

    payload = {
        "REPO_ROOT": str(fp.root),
        "FEATURE_DIR": str(fp.feature_dir),
        "SPEC_MD": str(fp.spec_md),
        "FEATURE_JSON": str(fp.feature_json),
        "PREFLIGHT_STATUS": str(fp.preflight_status),
    }

    if paths_only:
        if json_mode:
            sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
        else:
            for k, v in payload.items():
                sys.stdout.write(f"{k}={v}\n")
        return 0

    missing: list[str] = []
    if not fp.feature_dir.is_dir():
        missing.append("feature_dir")
    if not fp.spec_md.is_file():
        missing.append("spec.md")

    result = {**payload, "ok": len(missing) == 0, "missing": missing}
    if json_mode:
        sys.stdout.write(json.dumps(result, ensure_ascii=False) + "\n")
    else:
        if missing:
            sys.stderr.write(f"Missing: {', '.join(missing)}\n")
            return 1
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))