@AGENTS.md

## Claude Code notes

- Skills live in `.claude/skills/` and load automatically. Invoke a stage with `/uaqa-orchestrator`, `/uaqa-next`, `/uaqa-intake`, and so on.
- Check MCP connectors with `/mcp` when `uaqa-intake` runs preflight.
- Run helper scripts with `python3 scripts/python/<script>.py` (`py -3` on Windows). Install dependencies first: `pip install -r scripts/python/requirements.txt`.
