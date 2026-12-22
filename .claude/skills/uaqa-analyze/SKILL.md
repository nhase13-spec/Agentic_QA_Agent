---
name: uaqa-analyze
description: >-
  Analyze product requirements for gaps, conflicts, and testability. Produces gaps.json
  and updates spec.md open questions. Use for requirement gap analysis in UAQA.
---

Read safety profile reference first.

## Inputs

- `spec.md`, wiki/spec links, ticket description, optional Figma inventory.

## Outline

1. Extract atomic requirements: `FR-*`, `SC-*`, `US-*` (create ids if missing).
2. For each, score **testability** (clear actors, triggers, observable outcomes).
3. Detect **gaps**: missing acceptance rules, undefined errors, NFR holes (perf, security, a11y, i18n, offline).
4. Detect **conflicts** between sources; link to future `sources/differences.json` ids.
5. Write `analysis/gaps.json`:

```json
{
  "gaps": [{ "id": "GAP-001", "severity": "high", "topic": "", "recommendation": "" }],
  "conflicts": [{ "id": "CNF-001", "sources": [], "summary": "" }]
}
```

6. Mirror open rows in `spec.md` § Gaps and open questions.
7. **Ask runner** which gaps block testing vs can proceed with assumptions (record assumptions in spec).

## Completion

Gap counts by severity; blockers; next `/uaqa-sources`.