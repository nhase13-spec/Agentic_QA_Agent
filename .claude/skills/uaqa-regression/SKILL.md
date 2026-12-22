---
name: uaqa-regression
description: >-
  Regression impact analysis for a change: affected areas, suggested regression suites,
  and risk-ranked retest list. Universal Agentic QA.
---

## Outline

1. Inputs: `analysis/risks.json`, PR diff summary, RTM, existing coverage table from test plan.
2. Build component → requirement → case mapping for **changed** and **dependent** areas.
3. Write `analysis/regression-impact.md`:
   - Change summary (neutral, evidence-cited)
   - High-risk adjacencies
   - Recommended regression tiers: smoke / targeted / full
   - Cases to rerun (ids) vs defer with rationale
4. Update `traceability/rtm.csv` status column for `regression` candidates.

## Ask runner

Confirm regression tier and time budget; record in test plan § Exit criteria.

## Completion

Recommended suite size, `/uaqa-run` or `/uaqa-agentic` first if non-deterministic features changed.