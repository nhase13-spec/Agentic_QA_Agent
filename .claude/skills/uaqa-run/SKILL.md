---
name: uaqa-run
description: >-
  Execute test runs with real evidence; record results in execution folder, update RTM.
  Universal Agentic QA — test execution evidence. Do not fabricate pass/fail without running.
---

## Parts

| Code | Part |
|------|------|
| AUTO | Run automated tests when commands exist in repo or runner provides them |
| MAN | Manual execution checklist from `test-cases/cases.json` |

Read [safety-and-profile.md](../uaqa-common/references/safety-and-profile.md).

## No simulated execution

Do **not** mark PASS/FAIL from speculation. Each PASS/FAIL requires evidence under `execution/evidence/` (log, screenshot, CI link, or runner attestation in chat recorded in `notes`).

Exception: `kickoff.json` `dry_run_execution: true` — only then record outcomes SKIP or BLOCKED with reason; never PASS/FAIL.

## Neutral outcomes

| outcome | Meaning |
|---------|---------|
| PASS | Met expected result (evidence linked) |
| FAIL | Did not meet expected |
| BLOCKED | Could not run |
| SKIP | Out of scope this cycle |
| WAITING | Fix/build not ready |
| DEFERRED | Deferred by runner |
| NEEDS_HUMAN | Tool failed or judgment required |

## Rollup rules (`rollup_outcome`)

1. Any P0/P1 **FAIL** → `FAIL`.
2. Any P0/P1 **BLOCKED** → `BLOCKED` (or `FAIL` if runner treats blocked as failure).
3. Only P2+ failures → `PARTIAL`.
4. All executed cases **PASS** → `PASS`.
5. **WAITING** / **DEFERRED** only when declared in kickoff or case `notes`.

## Outline

1. Read `test-plan.md` and `kickoff.json`.
2. Run each case; capture evidence paths.
3. Write `execution/summary.json` per `.specify/contracts/execution-summary.schema.json`.
4. Run `python3 scripts/python/validate_artifacts.py --strict --warnings-as-errors` on `{FEATURE_DIR}` before G5. It checks schemas plus consistency: rollup vs case outcomes, evidence files exist, RTM/case/scenario/ledger references, RTM status vs outcome. Fix every error; resolve or explain each warning (for example a case with no result).
5. Sync `traceability/rtm.csv`.

## Gate G5

Runner reviewed failures; blockers documented.

## Safety

No destructive tests on production without explicit approval.