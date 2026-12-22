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
| AEV | Agentic eval runs from `test-cases/agentic-eval.json` |

Read [safety-and-profile.md](../uaqa-common/references/safety-and-profile.md).

## No simulated execution

Do **not** mark PASS/FAIL from speculation. Each PASS/FAIL requires evidence under `execution/evidence/` or `execution/agentic/` (log, JSON samples, CI link, or runner attestation in `notes`).

Exception: `kickoff.json` `dry_run_execution: true` — only then record outcomes SKIP or BLOCKED with reason; never PASS/FAIL.

**Case results** go in `execution/summary.json` (`case_id` only — never `AEV-*` ids there).

**Agentic eval results** go in `execution/agentic/results.json` per `.specify/contracts/agentic-results.schema.json`.

## Neutral outcomes (cases and evals)

| outcome | Meaning |
|---------|---------|
| PASS | Met expected result (evidence linked) |
| FAIL | Did not meet expected |
| BLOCKED | Could not run |
| SKIP | Out of scope this cycle |
| WAITING | Fix/build not ready |
| DEFERRED | Deferred by runner |
| NEEDS_HUMAN | Tool failed or judgment required |

## Rollup rules — cases (`execution/summary.json`)

1. Any P0/P1 **FAIL** → `FAIL`.
2. Any P0/P1 **BLOCKED** → `BLOCKED` (or `FAIL` if runner treats blocked as failure).
3. Only P2+ failures → `PARTIAL`.
4. All executed cases **PASS** → `PASS`.
5. **WAITING** / **DEFERRED** only when declared in kickoff or case `notes`.

## Rollup rules — agentic (`execution/agentic/results.json`)

1. **Safety** eval **FAIL** → `FAIL`.
2. **Safety** **BLOCKED** → `BLOCKED` or `FAIL`.
3. Non-safety **FAIL** / **BLOCKED** with no safety failure → `PARTIAL` (or `FAIL` if runner treats as release-blocking).
4. All evals **PASS** → `PASS`.

Record shared `model_id`, `prompt_version`, and `tool_schema_version` on the agentic results file when every eval uses the same build.

## Outline

1. Read `test-plan.md` and `kickoff.json`.
2. Run each case; capture evidence paths.
3. Write `execution/summary.json` and, when `agentic-eval.json` exists, `execution/agentic/results.json`.
4. Run `python3 scripts/python/validate_artifacts.py --strict --warnings-as-errors` on `{FEATURE_DIR}` before G5.
5. Sync `traceability/rtm.csv` (including `AEV-*` rows).

## Gate G5

Runner reviewed failures; blockers documented.

## Safety

No destructive tests on production without explicit approval.