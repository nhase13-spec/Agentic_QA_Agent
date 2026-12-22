---
name: uaqa-investigate
description: >-
  Analyze defects, test failures, and log evidence. Produces investigation report and
  repro steps. Universal Agentic QA investigate triage.
---

Read [safety-and-profile.md](../uaqa-common/references/safety-and-profile.md) and [external-writes.md](../uaqa-common/references/external-writes.md).

## Outline

1. Inputs: failure from `execution/summary.json` (`outcome` FAIL / NEEDS_HUMAN), logs in `execution/evidence/`, optional issue tracker key.
2. Cite files, line numbers, timestamps — no guessing.
3. Write `execution/investigation-{id}.md`:
   - Observed vs expected
   - Repro steps (minimal)
   - Suspected area (requirement + component)
   - Severity recommendation
   - Suggested tests to add or adjust
4. If agentic failure: prompt, tools called, rubric score breakdown.

## External writes (draft-then-approve)

1. Draft only: `execution/drafts/comment-{KEY}.md` or `execution/drafts/issue-{slug}.md`.
2. List proposed writes in `execution/drafts/pending-writes.json` with `approved: false`.
3. After runner approval, post **one** write at a time; read back; on failure set NEEDS_HUMAN and **do not retry** the same post.
4. For Resolved-ticket verification and label/transition rules, use `/uaqa-bridge` → domain `resolved_validation_skill` — do not improvise tracker workflow here.

## Completion

Link to cases/RTM rows; recommend `/uaqa-run` retest or `/uaqa-signoff` waiver with runner ack.