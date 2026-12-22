---
name: uaqa-next
description: >-
  Shows Universal Agentic QA progress for the active feature and suggests the next
  stage skill. Use when the user asks where they are in QA, what is next, or /uaqa-next.
---

# UAQA — Where am I?

## Outline

1. `python3 scripts/python/check_prerequisites.py --paths-only --json` → `FEATURE_DIR`.
2. `python3 scripts/python/qa_flow.py next --json`.
3. Present the stage table (done / pending) and explain the suggested skill in one paragraph.
4. Offer: run suggested skill, pick another, or re-run a stage.

No writes.