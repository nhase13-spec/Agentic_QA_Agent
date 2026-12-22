---
name: uaqa-bridge
description: >-
  Hand off from Universal Agentic QA sign-off to post-fix validation skills configured
  in qa-profile or domain extensions. Use after /uaqa-signoff when phase C or Resolved
  retest is needed.
---

Read [safety-and-profile.md](../uaqa-common/references/safety-and-profile.md).

## Resolve bridge target (in order)

1. `load_domain` → `extensions.resolved_validation_skill` (scripts: `common.load_domain`)
2. `qa-profile.yml` → `bridge_after_signoff_skill`
3. If empty: report "no bridge configured" and stop.

## Preconditions

- `signoff/package.md` approved, **or** runner skips sign-off and requests validation only.
- `kickoff.json` `phase` is **C**, or runner confirms Resolved / fix verification.

## Outline

1. Write `signoff/bridge-handoff.md` with work item key, build/branch, RTM rollup, open defects.
2. Tell the runner to invoke the configured skill in a **new** chat turn (that skill owns tracker writes), e.g.:

   ```text
   /<resolved_validation_skill>
   PROJ-2048 resolved-only — branch release/2026.12 (from kickoff.json)
   ```

3. Do not execute the target skill's write path from here.

## Completion

Target skill name and handoff path.