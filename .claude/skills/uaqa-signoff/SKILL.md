---
name: uaqa-signoff
description: >-
  Assemble QA sign-off package: coverage, risks, execution summary, open gaps, and
  recommendation. Universal Agentic QA final gate G6.
---

Read [safety-and-profile.md](../uaqa-common/references/safety-and-profile.md) and [external-writes.md](../uaqa-common/references/external-writes.md).

## Outline

1. Verify artifacts: spec, plan, RTM, scenarios, cases, `execution/summary.json` (including `rollup_outcome`).
2. Write `signoff/package.md`:
   - Scope and phase (from `kickoff.json` if present)
   - Requirement coverage (% FR/SC PASS or waived)
   - Risks accepted / deferred
   - Defects summary (map to neutral outcomes)
   - Agentic eval summary (if any)
   - Recommendation: ship | ship with waivers | hold
3. Write `signoff/metadata.json` with paths and hashes for audit.
4. **Tracker updates:** if `kickoff.json` `external_writes_approved` is true, prepare `signoff/drafts/tracker-updates.json` and draft bodies under `signoff/drafts/`; post only approved rows per external-writes rules.
5. **Ask runner** for final sign-off; never self-approve release.

## Gate G6

Runner explicit approval in `signoff/package.md` § Approval.

## Bridge

When phase is **C** (or runner confirms Resolved) and `kickoff.json` `run_resolved_validation_after_signoff` is not false:

- If domain or profile names a `resolved_validation_skill`, completion report must say: **Next: `/uaqa-bridge`**.

## Completion

One-paragraph verdict, artifact links, and optional bridge command.