#!/usr/bin/env python3
"""Shared path resolution for Universal Agentic QA Agent."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


def repo_root() -> Path:
    """Walk up from this file until .specify/ exists."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / ".specify").is_dir():
            return parent
    return here.parents[2]


def load_yaml_minimal(path: Path) -> dict:
    """Tiny YAML subset parser (key: value and lists) — avoids extra deps."""
    if not path.is_file():
        return {}
    data: dict = {}
    current_list_key: str | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line.strip().startswith("- ") and current_list_key:
            data.setdefault(current_list_key, []).append(line.strip()[2:].strip().strip('"'))
            continue
        current_list_key = None
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if not val:
            current_list_key = key
            data[key] = []
        elif val in {"true", "false"}:
            data[key] = val == "true"
        else:
            data[key] = val.strip('"')
    return data


@dataclass(frozen=True)
class FeaturePaths:
    root: Path
    feature_dir: Path
    spec_md: Path
    feature_json: Path
    preflight_dir: Path
    preflight_status: Path


def _load_profile(root: Path) -> dict:
    for name in ("qa-profile.yml", "qa-profile.yaml"):
        p = root / ".specify" / name
        if p.is_file():
            return load_yaml_minimal(p)
    return load_yaml_minimal(root / ".specify" / "qa-profile.template.yml")


def feature_root_dir(root: Path | None = None) -> Path:
    root = root or repo_root()
    profile = _load_profile(root)
    rel = profile.get("feature_root") or "specs"
    env = os.environ.get("UAQA_FEATURE_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    out = (root / rel).resolve()
    out.mkdir(parents=True, exist_ok=True)
    return out


def _read_feature_json(root: Path) -> dict | None:
    fj = root / ".specify" / "feature.json"
    if not fj.is_file():
        return None
    return json.loads(fj.read_text(encoding="utf-8"))


def get_feature_paths(root: Path | None = None) -> FeaturePaths:
    root = root or repo_root()
    meta = _read_feature_json(root)
    if meta and meta.get("feature_dir"):
        feature_dir = Path(meta["feature_dir"])
        if not feature_dir.is_absolute():
            feature_dir = (root / feature_dir).resolve()
    else:
        feature_dir = feature_root_dir(root)
    preflight = feature_dir / "preflight"
    return FeaturePaths(
        root=root,
        feature_dir=feature_dir,
        spec_md=feature_dir / "spec.md",
        feature_json=feature_dir / "feature.json",
        preflight_dir=preflight,
        preflight_status=preflight / "status.json",
    )


def next_sequential_prefix(feature_root: Path) -> str:
    feature_root.mkdir(parents=True, exist_ok=True)
    max_n = 0
    for child in feature_root.iterdir():
        if not child.is_dir():
            continue
        m = re.match(r"^(\d{3})-", child.name)
        if m:
            max_n = max(max_n, int(m.group(1)))
    return f"{max_n + 1:03d}"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()