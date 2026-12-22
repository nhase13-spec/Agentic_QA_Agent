---
name: uaqa-sources
description: >-
  Gather and parse requirements sources (Jira, Confluence, Figma, PR diff, local specs).
  Build parsed.json and resolve differences. Universal Agentic QA step 3.
---

## Parts

| Code | Output |
|------|--------|
| PAR | `sources/parsed.json` |
| DIF | `sources/differences.json`, `sources/rationale.json` |

## PAR — Parse

1. Collect sources in priority order: signed spec → wiki → ticket → design → PR description → code comments.
2. For each source: record in `evidence/ledger.json` (`E-###`, locator, excerpt hash).
3. `sources/parsed.json`: requirements, scenarios mentioned, APIs, flags, out-of-scope.

## DIF — Differences

1. Compare sources pairwise; emit `DIF-*` when texts disagree on behavior.
2. For each difference, **ask runner**: prefer A, prefer B, or escalate.
3. Write `sources/rationale.json` with decisions; unresolved → G1 closed.

## Gate G1

Proceed to review only when every `DIF-*` has a decision or explicit deferral with owner.

## Completion

Source count, open differences, `/uaqa-review`.