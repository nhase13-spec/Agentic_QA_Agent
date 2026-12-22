---
name: uaqa-checklist
description: >-
  Generate QA scenarios and detailed test cases with requirement ids. Outputs
  scenarios.json and cases.json. Universal Agentic QA test design step.
---

## Parts

| Code | Output |
|------|--------|
| SCN | `checklists/scenarios.json` |
| CASES | `test-cases/cases.json` |

Prefix scenarios with domain `scenario_prefixes` (default `TC-`, `NEG-`, `EDGE-`).

## SCN — Scenarios

1. Cover every P1 user story + risks + UX test points + gap mitigations.
2. Validate: `python3 scripts/python/validate_artifacts.py --feature-dir {FEATURE_DIR}` after writing JSON (fix schema errors before continuing).
3. Each scenario lists `requirement_ids` and `evidence_ids`.

## CASES — Detailed cases

For each scenario, expand steps:

```json
{
  "cases": [{
    "id": "TC-001",
    "scenario_id": "TC-001",
    "title": "",
    "preconditions": [],
    "steps": [{ "action": "", "expected": "" }],
    "requirement_ids": ["FR-001"],
    "priority": "P1",
    "automation": "manual|TBD|script"
  }]
}
```

Negative and edge cases use `NEG-*` / `EDGE-*` ids.

## Gate G3

Every in-scope FR/SC maps to ≥1 case id in RTM (update `traceability/rtm.csv`).

## Completion

Counts P0–P3, `/uaqa-regression` or `/uaqa-agentic` if AI scope.