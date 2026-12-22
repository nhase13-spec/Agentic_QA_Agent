---
agent: agent
description: Run one Universal Agentic QA (UAQA) stage for the active feature folder
---

Read `AGENTS.md` and, if present, `{FEATURE_DIR}/kickoff.json`.

The user names a stage (for example `uaqa-intake`, `uaqa-plan`, `uaqa-run`). Open the matching skill under `.claude/skills/<stage>/SKILL.md` and follow it.

Use `python scripts/python/qa_flow.py next --json` to confirm progress. On Windows you may use `py -3` instead of `python`.

In VS Code chat you can also type `/` followed by a stage name (for example `/uaqa-intake`): agent skills appear as slash commands next to prompt files. Elsewhere, paste the stage name in chat.