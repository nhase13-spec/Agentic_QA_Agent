---
name: uaqa-agentic
description: >-
  Design tests for agentic AI applications: rubrics, golden sets, tool-use contracts,
  safety and regression sampling. Universal Agentic QA — LLM and agent testing.
---

Use when the feature includes LLM, agent, copilot, or non-deterministic workflows.

## Principles

- Assert **constraints** and **rubrics**, not verbatim free text (unless exact UI copy).
- Record: model id, prompt version, tool schema version, temperature/seed policy.
- Separate **capability** evals from **safety** evals from **tool-correctness** evals.

## Outline

1. Identify agent surfaces: inputs, tools, memory, human approval gates, fallbacks.
2. Write `test-cases/agentic-eval.json`:

```json
{
  "evals": [{
    "id": "AEV-001",
    "requirement_ids": ["FR-001"],
    "category": "capability|safety|tool_use|regression",
    "prompt_fixture": "path or inline ref",
    "rubric": [{ "criterion": "", "weight": 1, "pass_if": "" }],
    "must_not": ["forbidden outputs or actions"],
    "sample_size": 5,
    "baseline_run_id": ""
  }]
}
```

3. Add golden conversations / tool mocks under `{FEATURE_DIR}/assets/agentic/`.
4. Link AEV ids in RTM with level `agentic`.
5. Plan human review for subjective rubric items.

## Execution hint

During `/uaqa-run` (**AEV** part), store sample outputs under `execution/agentic/` and record outcomes in **`execution/agentic/results.json`** (not `execution/summary.json`). Link RTM rows with level `agentic`.

Write one `execution/agentic/<eval-id>-samples.json` per eval and cite it in that eval's `evidence`: `{ "eval_id": "AEV-001", "passed_samples": 5, "failed_samples": 0, "samples": [{ "id": "S1", "passed": true }] }` (`samples` is optional). `passed_samples + failed_samples` must equal the eval's `sample_size`; a PASS needs `failed_samples` of 0 and a FAIL needs at least 1. See `.specify/contracts/agentic-samples.schema.json`.

## Completion

Eval count by category; readiness for `/uaqa-run`.