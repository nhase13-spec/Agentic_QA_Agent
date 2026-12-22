---
name: uaqa-review
description: >-
  Review specification quality and code/PR change for test risk. Outputs review-summary
  and risk register. Universal Agentic QA — spec and change review.
---

## Parts

| Code | Part | Output |
|------|------|--------|
| SPC | Spec review | `analysis/spec-review.md` |
| RSK | Change risk scan | `analysis/risks.json` |

After both parts, write `analysis/review-summary.md` (executive summary + pointers to the files above).

## SPC — Spec review (Phase A emphasis)

1. Check clarity, measurable SC, edge/error coverage, traceability hooks.
2. Use `checklists/requirements-quality.md`; add findings with severity.
3. No code required; cite spec sections only.

## RSK — Risk scan (Phase B/C)

1. If PR/commit links in `spec.md`: read diff via `gh` or git (read-only).
2. Map touched modules to requirements; note blast radius, migrations, feature flags, API breaks.
3. `analysis/risks.json`: `RSK-*`, severity, suggested checks, linked requirements.
4. **Ask runner** to confirm or adjust severity before plan stage.

## Completion

Top risks, spec review pass/fail, `/uaqa-plan`.