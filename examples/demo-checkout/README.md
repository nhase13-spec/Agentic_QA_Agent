# Demo feature (static example)

A fictional checkout API change (`PROJ-2048`, phase B, domain `general`) showing **internally consistent** artifacts from intake through execution. Everything here is invented.

CI runs `validate_artifacts.py --strict --warnings-as-errors` on this folder, so it also serves as a regression fixture for the validator.

What the example demonstrates:

- The RTM, scenarios, cases, ledger and results all reference each other correctly.
- Rollup is `PARTIAL` because the only failure (`EDGE-001`) is P2. A P0/P1 failure would force `FAIL`.
- `TC-002` is `SKIP` with a reason, and its RTM status mirrors that outcome.
- PASS and FAIL results each cite an evidence file that exists (or a ledger id).

- `test-cases/agentic-eval.json` shows two agentic evals (`AEV-001` tool use, `AEV-002` safety) with a fixture under `assets/agentic/`, rubric weights, `must_not` lists, and the model, prompt, and tool-schema versions. They are planned, not yet run, so their RTM rows say `not_run` and `execution/summary.json` has no `AEV-*` results.

Stages not shown (sources, review, plan, sign-off) produce markdown or free-form files that the validator does not check.

Copy patterns into `specs/<your-feature>/`; `qa_flow.py` does not read this folder.
