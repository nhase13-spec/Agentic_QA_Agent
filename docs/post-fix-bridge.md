# Post-fix validation bridge

UAQA ends at **sign-off** with a local artifact pack (`signoff/package.md`, RTM, execution summaries). Many teams run a **second** agent skill after merge or on **Resolved** tickets — one that owns **build verification** and **issue-tracker writes** (comments, labels, transitions).

The bridge stage **`/uaqa-bridge`** does not run that skill. It writes a handoff packet and tells you how to invoke the configured skill in a **separate** turn so its gates and write rules stay intact.

## When to use it

| Situation | Use bridge? |
|-----------|----------------|
| Phase **C** or ticket **Resolved**, fix verification on an installed build | Yes, after `/uaqa-signoff` |
| Phase **A/B** only (spec or open PR) | Usually no — stay in UAQA |
| You have no post-fix skill installed | Skip; leave `resolved_validation_skill` empty |

## Configuration

Resolution order (first non-empty wins):

1. `.specify/domains/{domain}.yml` → `extensions.resolved_validation_skill`
2. `.specify/qa-profile.yml` → `bridge_after_signoff_skill`

Example domain snippet: `.specify/domains/issues-validation.example.yml`.

Set `kickoff.json` → `run_resolved_validation_after_signoff` to `false` to skip the bridge recommendation after sign-off.

## What the bridge produces

- **`signoff/bridge-handoff.md`** — work item, build/branch, rollup outcomes, open defects, links to RTM and execution files
- Chat instruction to run your skill, e.g. `/your-org-issues-validation PROJ-123 resolved-only …`

## What UAQA does *not* do

- No Jira/Linear comments, labels, or transitions from the bridge skill
- No duplicate logic from your post-fix pack — install that skill beside UAQA (see [PORTABILITY.md](../PORTABILITY.md))

## Typical flow

```text
/uaqa-orchestrator  →  … stages …  →  /uaqa-signoff
/uaqa-bridge        →  read handoff  →  /<resolved_validation_skill>  (new invocation)
```

For draft-then-approve rules inside UAQA (before sign-off), see `.claude/skills/uaqa-common/references/external-writes.md`.