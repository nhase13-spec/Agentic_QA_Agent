---
name: uaqa-bridge
description: >-
  Hand off from Universal Agentic QA sign-off to post-fix validation skills (e.g.
  agentic-issues-validation). Reads bridge config from qa-profile and domain extensions.
  Use after /uaqa-signoff when phase C or Resolved retest is needed.
---

Read `.cursor/skills/uaqa-common/references/safety-and-profile.md`.

## Resolve bridge target (in order)

1. `.specify/domains/{domain}.yml` → `extensions.resolved_validation_skill`
2. `.specify/qa-profile.yml` → `bridge_after_signoff_skill` (top-level key)
3. If empty: report "no bridge configured" and stop.

Never hardcode skill names beyond what YAML names.

## Preconditions

- `{FEATURE_DIR}/signoff/package.md` exists with runner approval recorded, **or** runner explicitly skips sign-off and requests validation only.
- `kickoff.json` `phase` is **C** or runner confirms ticket is **Resolved** / ready for fix verification.

## Outline

1. Summarize UAQA artifacts for the handoff packet `signoff/bridge-handoff.md`:
   - Work item key, phase, build/branch from `kickoff.json` / `test-plan.md`
   - Link `traceability/rtm.csv`, `execution/summary.json` rollup_outcome
   - Open defects and waived requirements from `signoff/package.md`
2. Print the exact next command for the runner, e.g.:

   ```text
   /agentic-issues-validation
   FUS-12345 resolved-only — Fusion branch release/2026.1 (answers from kickoff)
   ```

3. **Do not** run the target skill's Jira writes from this bridge; invoke the target skill as a separate invocation so its hard rules and gates apply.

## Completion

Bridge target skill name, handoff path, and whether validation was started or deferred.