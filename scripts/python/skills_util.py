#!/usr/bin/env python3
"""Helpers for reading Agent Skills (SKILL.md with YAML frontmatter)."""

from __future__ import annotations

from pathlib import Path

from common import load_yaml_text, repo_root

SKILLS_REL = ".claude/skills"


def skills_dir(root: Path | None = None) -> Path:
    return (root or repo_root()) / SKILLS_REL


def split_frontmatter(text: str) -> tuple[dict, str]:
    """Return (frontmatter dict, body). Raises ValueError if frontmatter is missing."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with '---' frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise ValueError("SKILL.md frontmatter is not closed") from None
    meta = load_yaml_text("\n".join(lines[1:end]))
    body = "\n".join(lines[end + 1 :]).lstrip("\n")
    return meta, body


def list_skills(root: Path | None = None) -> list[Path]:
    """Skill directories that contain a SKILL.md, sorted by name."""
    base = skills_dir(root)
    return sorted(p for p in base.iterdir() if (p / "SKILL.md").is_file())


def support_dirs(root: Path | None = None) -> list[Path]:
    """Directories under skills/ without a SKILL.md (shared references)."""
    base = skills_dir(root)
    return sorted(p for p in base.iterdir() if p.is_dir() and not (p / "SKILL.md").is_file())
