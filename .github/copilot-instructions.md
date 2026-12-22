# Universal agentic QA

This repository is a specification-driven QA workflow. When asked to do QA, test planning, traceability, or SDD validation:

1. Follow `AGENTS.md` and `.specify/constitution.md`.
2. Use the `uaqa-*` agent skills (in `.claude/skills/`, or `.github/skills/` if installed there) instead of ad-hoc workflows. If skills are unavailable, follow `docs/generic-playbook.md`.
3. Read project settings from `.specify/qa-profile.yml` and `.specify/domains/*.yml`. Never hardcode product, host, or organization names.
4. Treat external systems (issue tracker, wiki, design tool, git host, CI) as read-only unless the user explicitly approves a write. Draft first, then post one approved item at a time.
5. Cite evidence ids (`E-###`) for claims about product behavior. Never record PASS or FAIL without real evidence.
6. Ask the user for scope, risk acceptance, difference resolution, and sign-off. Never self-approve a release.

Run helper scripts with `python3 scripts/python/<script>.py` (`py -3` on Windows). Validate artifacts with `python3 scripts/python/validate_artifacts.py --feature-dir <folder> --strict --warnings-as-errors`.
