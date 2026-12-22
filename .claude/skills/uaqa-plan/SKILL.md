---
name: uaqa-plan
description: >-
  Write the QA test plan and requirement traceability matrix (RTM). Universal Agentic
  QA step 5 — test planning and traceability.
---

## Parts

| Code | Output |
|------|--------|
| PLN | `test-plan.md` |
| RTM | `traceability/rtm.csv` |

## PLN

1. Inputs: `spec.md`, `sources/*.json`, `analysis/risks.json`, constitution.
2. Fill `.specify/templates/test-plan-template.md` → `test-plan.md`.
3. Platforms from domain `platform_matrix_default` unless runner overrides.
4. Document automation split: unit / integration / e2e / manual / agentic eval.
5. **Existing coverage**: search repo tests for touched areas; record gaps (no single-name search conclusion).

## RTM

1. One row per requirement ↔ planned test case id (may be provisional `TC-*`).
2. Start from `.specify/templates/rtm-template.csv`; expand to cover all FR and SC.
3. Columns: requirement_id, summary, test_case_id, level, automation, status, notes.

## Gate G2

Runner confirms plan scope and RTM completeness for in-scope requirements.

## Completion

`test-plan.md`, `traceability/rtm.csv`, `/uaqa-checklist`.