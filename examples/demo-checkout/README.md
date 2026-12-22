# Demo feature (static example)

A fictional checkout API change (`PROJ-2048`, phase B, domain `general`) showing **internally consistent** artifacts from intake through execution. Everything here is invented.

CI runs `validate_artifacts.py --strict --warnings-as-errors` on this folder, so it also serves as a regression fixture for the validator.

What the example demonstrates:

- The RTM, scenarios, cases, ledger and results all reference each other correctly.
- Rollup is `PARTIAL` because the only failure (`EDGE-001`) is P2. A P0/P1 failure would force `FAIL`.
- `TC-002` is `SKIP` with a reason, and its RTM status mirrors that outcome.
- PASS and FAIL results each cite an evidence file that exists (or a ledger id).

- `test-cases/agentic-eval.json` plus **`execution/agentic/results.json`** (separate from case `execution/summary.json`) with PASS on both evals, sample evidence files, and matching RTM `pass` rows.

Stages not shown (sources, review, plan, sign-off) produce markdown or free-form files that the validator does not check.

Copy patterns into `specs/<your-feature>/`; `qa_flow.py` does not read this folder.
