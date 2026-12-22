---
name: uaqa-run
description: >-
  Execute or simulate test runs, record results in execution folder, update RTM status.
  Universal Agentic QA — test execution evidence.
---

## Parts

| Code | Part |
|------|------|
| AUTO | Run automated tests when commands exist in repo or runner provides them |
| MAN | Manual execution checklist from `test-cases/cases.json` |

Read `.cursor/skills/uaqa-common/references/safety-and-profile.md`.

## Neutral outcomes

Use **outcome** values aligned with post-fix validation (product-agnostic, not `AIV-*` labels):

| outcome | Meaning |
|---------|---------|
| PASS | Met expected result |
| FAIL | Did not meet expected |
| BLOCKED | Could not run (env, data, access) |
| SKIP | Out of scope this cycle |
| WAITING | Fix/build not ready (same semantics as operational validation) |
| DEFERRED | Explicitly deferred by runner |
| NEEDS_HUMAN | Tool failed or judgment required |

Map legacy `pass`/`fail` to PASS/FAIL in `legacy_status` if needed.

## Outline

1. Read `test-plan.md` environment and `kickoff.json` build/branch when present.
2. For each case: run or guide runner; capture logs/screenshots under `execution/evidence/`.
3. Write `execution/summary.json` per `.specify/contracts/execution-summary.schema.json`:

```json
{
  "schema_version": "1.0",
  "build": "",
  "environment": "",
  "started_at": "",
  "finished_at": "",
  "rollup_outcome": "PASS",
  "results": [
    {
      "case_id": "TC-001",
      "outcome": "PASS",
      "legacy_status": "pass",
      "evidence": [],
      "notes": ""
    }
  ]
}
```

4. Set `rollup_outcome`: FAIL if any P0/P1 case FAIL; PARTIAL if only lower priority failures; WAITING/DEFERRED only when runner declared in kickoff.
5. Sync `traceability/rtm.csv` status column (use outcome or pass/fail for spreadsheets).
6. Failures → `/uaqa-investigate`.

## Gate G5

Runner reviewed failures; blockers documented; retest list explicit.

## Safety

Do not run destructive tests on production without explicit approval.