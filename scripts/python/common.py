#!/usr/bin/env python3
"""Shared path resolution for Universal Agentic QA Agent."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

_TICKET_FOLDER_RE = re.compile(r"^[A-Za-z][A-Za-z0-9]+-\d+$")


def repo_root() -> Path:
    """Walk up from this file until .specify/ exists."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / ".specify").is_dir():
            return parent
    return here.parents[2]


def load_yaml(path: Path) -> dict:
    """Load a YAML mapping. Requires PyYAML (see requirements.txt)."""
    if not path.is_file():
        return {}
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover
        raise SystemExit(
            "PyYAML is required. Run: pip install -r scripts/python/requirements.txt"
        ) from exc
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected YAML mapping in {path}")
    return data


def load_yaml_text(text: str) -> dict:
    """Parse a YAML mapping from a string (used for SKILL.md frontmatter)."""
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover
        raise SystemExit(
            "PyYAML is required. Run: pip install -r scripts/python/requirements.txt"
        ) from exc
    data = yaml.safe_load(text)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError("Expected a YAML mapping")
    return data


def load_domain(root: Path, domain_id: str) -> dict:
    path = root / ".specify" / "domains" / f"{domain_id}.yml"
    if not path.is_file():
        path = root / ".specify" / "domains" / "general.yml"
    return load_yaml(path)


def safe_feature_folder_name(ticket_or_name: str) -> str:
    raw = ticket_or_name.strip()
    if not raw:
        raise ValueError("empty feature name")
    if ".." in raw or "/" in raw or "\\" in raw:
        raise ValueError("feature name must not contain path segments")
    if _TICKET_FOLDER_RE.match(raw):
        return raw
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "-", raw).strip("-")
    if not slug:
        raise ValueError("invalid feature name")
    return slug[:64]


def relativize_to_repo(root: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


@dataclass(frozen=True)
class FeaturePaths:
    root: Path
    feature_dir: Path
    spec_md: Path
    feature_json: Path
    preflight_dir: Path
    preflight_status: Path
    intake_complete: Path


def _load_profile(root: Path) -> dict:
    for name in ("qa-profile.yml", "qa-profile.yaml"):
        p = root / ".specify" / name
        if p.is_file():
            return load_yaml(p)
    return load_yaml(root / ".specify" / "qa-profile.template.yml")


def feature_root_dir(root: Path | None = None) -> Path:
    root = root or repo_root()
    profile = _load_profile(root)
    rel = profile.get("feature_root") or "specs"
    env = os.environ.get("UAQA_FEATURE_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    out = (root / str(rel)).resolve()
    out.mkdir(parents=True, exist_ok=True)
    return out


def _read_feature_json(root: Path) -> dict | None:
    fj = root / ".specify" / "feature.json"
    if not fj.is_file():
        return None
    return json.loads(fj.read_text(encoding="utf-8"))


def resolve_feature_dir(root: Path, feature_dir_value: str) -> Path:
    p = Path(feature_dir_value)
    if p.is_absolute():
        return p.resolve()
    return (root / p).resolve()


def get_feature_paths(root: Path | None = None) -> FeaturePaths:
    root = root or repo_root()
    meta = _read_feature_json(root)
    if meta and meta.get("feature_dir"):
        feature_dir = resolve_feature_dir(root, str(meta["feature_dir"]))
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
        intake_complete=feature_dir / "checklists" / "intake-complete.json",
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


def intake_is_complete(fp: FeaturePaths) -> bool:
    if not fp.intake_complete.is_file():
        return False
    try:
        data = json.loads(fp.intake_complete.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    return data.get("complete") is True