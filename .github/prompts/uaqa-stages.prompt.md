---
mode: agent
description: Run one Universal Agentic QA (UAQA) stage for the active feature folder
---

Read `AGENTS.md` and, if present, `{FEATURE_DIR}/kickoff.json`.

The user names a stage (for example `uaqa-intake`, `uaqa-plan`, `uaqa-run`). Open the matching skill under `.claude/skills/<stage>/SKILL.md` and follow it.

Use `python scripts/python/qa_flow.py next --json` to confirm progress. On Windows you may use `py -3` instead of `python`.

Slash invocation of this prompt in Copilot is **not verified** on all versions; pasting the stage name in chat is the reliable path.