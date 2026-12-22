#!/usr/bin/env python3
"""Install the uaqa-* skills into the folder each AI tool reads.

Source of truth is `.claude/skills/` in this repository. Claude Code reads it
natively; Cursor and VS Code Copilot also load it for compatibility. Use this
script to copy skills into another project, or into a tool's native folder.

Targets
  claude   .claude/skills    Claude Code (also read by Cursor and VS Code Copilot)
  cursor   .cursor/skills    Cursor
  copilot  .github/skills    GitHub Copilot (VS Code, CLI, cloud agent)
  agents   .agents/skills    Codex (also read by Cursor and VS Code Copilot)
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import repo_root  # noqa: E402
from skills_util import list_skills, skills_dir, support_dirs  # noqa: E402

TARGETS = {
    "claude": ".claude/skills",
    "cursor": ".cursor/skills",
    "copilot": ".github/skills",
    "agents": ".agents/skills",
}
_IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc")
_RUNTIME_IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "qa-profile.yml", "feature.json")


def _remove(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        shutil.rmtree(path)


def _place(src: Path, dst: Path, *, force: bool, symlink: bool, ignore, dry_run: bool) -> str:
    if dst.exists() or dst.is_symlink():
        if not force:
            return "skipped (exists)"
        if not dry_run:
            _remove(dst)
    if dry_run:
        return "would install"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if symlink:
        dst.symlink_to(src.resolve(), target_is_directory=src.is_dir())
        return "symlinked"
    if src.is_dir():
        shutil.copytree(src, dst, ignore=ignore)
    else:
        shutil.copy2(src, dst)
    return "installed"


def install(root: Path, project: Path, targets: list[str], *, force=False, symlink=False,
            with_runtime=False, dry_run=False) -> dict:
    src_root = skills_dir(root)
    summary: dict = {"project_root": str(project), "targets": {}, "runtime": {}, "warnings": []}
    skill_dirs = list_skills(root) + support_dirs(root)

    for target in targets:
        dest_root = project / TARGETS[target]
        if dest_root.resolve() == src_root.resolve():
            summary["targets"][target] = {"dest": TARGETS[target], "note": "already the source folder"}
            continue
        results = {
            d.name: _place(d, dest_root / d.name, force=force, symlink=symlink, ignore=_IGNORE, dry_run=dry_run)
            for d in skill_dirs
        }
        summary["targets"][target] = {"dest": TARGETS[target], "skills": results}

    if with_runtime:
        for rel, ignore in ((".specify", _RUNTIME_IGNORE), ("scripts/python", _RUNTIME_IGNORE)):
            src = root / rel
            dst = project / rel
            if dst.resolve() == src.resolve():
                summary["runtime"][rel] = "already the source folder"
                continue
            if rel == "scripts/python":
                ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "tests")
            summary["runtime"][rel] = _place(src, dst, force=force, symlink=False, ignore=ignore, dry_run=dry_run)

    if (project / TARGETS["claude"]).is_dir() and any(t != "claude" for t in targets):
        summary["warnings"].append(
            f"{TARGETS['claude']} also exists in the project. Cursor and VS Code Copilot read it as well as "
            "their native folder, so each skill may be listed twice. Delete one copy if that bothers you."
        )
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", action="append", required=True,
                        help="claude | cursor | copilot | agents | all (repeatable or comma separated)")
    parser.add_argument("--project-root", default="", help="Project to install into (default: this repository)")
    parser.add_argument("--with-runtime", action="store_true",
                        help="Also copy .specify/ and scripts/python/ (needed for a full workflow in another project)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing skill folders")
    parser.add_argument("--symlink", action="store_true", help="Symlink skill folders instead of copying")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    wanted: list[str] = []
    for item in args.target:
        wanted.extend(x.strip() for x in item.split(",") if x.strip())
    if "all" in wanted:
        wanted = list(TARGETS)
    unknown = [t for t in wanted if t not in TARGETS]
    if unknown:
        print(json.dumps({"error": f"unknown target(s): {unknown}", "valid": sorted(TARGETS)}), file=sys.stderr)
        return 2

    root = repo_root()
    project = Path(args.project_root).expanduser().resolve() if args.project_root else root
    summary = install(root, project, list(dict.fromkeys(wanted)), force=args.force, symlink=args.symlink,
                      with_runtime=args.with_runtime, dry_run=args.dry_run)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
