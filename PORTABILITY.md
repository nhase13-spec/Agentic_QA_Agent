# Portability

The `uaqa-*` skills use the open Agent Skills format (a folder with a `SKILL.md` and YAML frontmatter), so one set of files works in several tools. Skill text is tool-neutral: shared references use links relative to each `SKILL.md`, and tool-specific steps name the equivalent in each tool.

## Supported tools

| Tool | Reads skills from | Instruction file | Invoke a stage |
|------|-------------------|------------------|----------------|
| Claude Code | `.claude/skills/` (native) | `CLAUDE.md` (imports `AGENTS.md`) | `/uaqa-orchestrator`, `/uaqa-next`, `/uaqa-intake`, ... |
| Cursor | `.cursor/skills/`, `.agents/skills/` (native); `.claude/skills/` (compatibility) | `.cursor/rules/universal-agentic-qa.mdc`, `AGENTS.md` | `/uaqa-...` or ask in Agent chat |
| GitHub Copilot (VS Code, CLI, cloud agent) | `.github/skills/` (native); `.claude/skills/`, `.agents/skills/` | `.github/copilot-instructions.md`, optional `.github/prompts/uaqa-stages.prompt.md`, `AGENTS.md` | VS Code chat: `/uaqa-intake` (skills appear as slash commands); elsewhere ask: "Run stage uaqa-intake" |
| Codex | `.agents/skills/` | `AGENTS.md` | Ask in chat |
| Any other assistant | none needed | paste or attach `docs/generic-playbook.md` | "Run stage uaqa-intake for PROJ-123" |

The repository ships one copy of the skills, in `.claude/skills/`. Claude Code reads it directly, and Cursor and VS Code Copilot list it as a compatible location, so a fresh clone works in all three with no setup. Folder locations were checked against each vendor's documentation (Claude Code skills, Cursor skills, VS Code agent skills) on 2026-12-22. They change between releases, so confirm against your version.

## Install

### Use this repository directly

Clone it, open the folder in your tool, and follow the Quick start in the README.

### Add the skills to another project

From a clone of this repository:

```bash
# Skills only, into the folders you choose (claude | cursor | copilot | agents | all)
python3 scripts/python/install_skills.py --target claude,copilot --project-root /path/to/your/project

# Skills plus the runtime the skills call (.specify/ and scripts/python/)
python3 scripts/python/install_skills.py --target claude --with-runtime --project-root /path/to/your/project
```

Existing folders are skipped unless you pass `--force`. `--symlink` links instead of copying, and `--dry-run` shows what would happen. Then, in the target project, copy `.specify/qa-profile.template.yml` to `.specify/qa-profile.yml` and edit it.

The helper scripts need **Python 3.10+** and `pip install -r scripts/python/requirements.txt`. GitHub Actions runs the same suite on **Ubuntu, macOS, and Windows** with Python **3.10** and **3.12** (see `.github/workflows/ci.yml`). On Windows locally, `py -3` is equivalent to `python3` on Unix.

### Use the generic playbook

`docs/generic-playbook.md` contains every stage, the references, the constitution, and a stage-to-artifact table in one file. Attach or paste it into any assistant, then ask for one stage at a time. It is generated, so rebuild it after changing a skill:

```bash
python3 scripts/python/build_playbook.py          # write
python3 scripts/python/build_playbook.py --check  # CI: fail if stale
```

## What the skills ask for, by tool

| The skill says | Cursor | Claude Code | Copilot | Anywhere else |
|----------------|--------|-------------|---------|---------------|
| Ask the runner | Question tool in Agent chat | Ask in chat | Ask in chat | One numbered chat message |
| Check an MCP server is connected | `GetDynamicTools` | `/mcp` | Tools picker | Ask the runner and record the answer |
| Run a script | Terminal tool | Bash tool | Terminal tool | Run it yourself and paste the output |
| Read a linked reference | Opens the relative link | Opens the relative link | Opens the relative link | Appendices A to C of the playbook |

## Avoid duplicate skill listings

Cursor and VS Code Copilot read `.claude/skills/` as well as their own folder. If you also install into `.cursor/skills/` or `.github/skills/` while `.claude/skills/` exists, each skill may appear twice. The copies are identical, so nothing breaks, but you can delete one set. `install_skills.py` prints a warning in that case.

## Known limits

- Slash commands for skills are documented for Claude Code and for VS Code Copilot chat. For Cursor, Copilot CLI, and the Copilot cloud agent, invoke by name in chat; the slash form depends on your version.
- `$ARGUMENTS` in `uaqa-intake` is substituted by tools that support it. Elsewhere, the assistant treats the text after the stage name as the input.
- The helper scripts are optional conveniences. Without them, follow Appendix E of the playbook to see which file proves each stage is done.
- Agentic eval results live in **`execution/agentic/results.json`**, not in `execution/summary.json` (case ids only). When `test-cases/agentic-eval.json` exists, strict validation requires the agentic results file.
- Post-fix validation after UAQA sign-off: configure `bridge_after_signoff_skill` / `extensions.resolved_validation_skill` and read **[docs/post-fix-bridge.md](docs/post-fix-bridge.md)**.
