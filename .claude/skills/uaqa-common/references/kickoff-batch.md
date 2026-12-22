# Kickoff batch (ask once)

Used by `/uaqa-orchestrator` in **continuous** mode and optionally at the start of **guided** mode when the user did not already answer.

Collect answers in **one** round: your platform's structured-question tool if it has one, otherwise one chat message with numbered replies. Do not re-ask later unless the user changes scope.

| Topic | Question | Default if skipped |
|-------|----------|-------------------|
| Work item | Ticket key or feature name? | From `--ticket` / setup script |
| Phase | A spec only, B PR open, C merged/Resolved? | A |
| Build / version | What build or commit is under test? | TBD in test plan |
| Branch / stream | Release branch, develop, or feature branch? | From PR or ask |
| Design | Figma or UX link? (skip if API-only) | none |
| External writes | Approve issue-tracker comments/transitions at sign-off? | no — drafts only |
| Resolved validation | After sign-off, run domain `resolved_validation_skill`? | yes when phase C and skill configured |

Record answers in `{FEATURE_DIR}/kickoff.json`:

```json
{
  "work_item_key": "",
  "phase": "A",
  "build": "",
  "branch": "",
  "figma_url": "",
  "external_writes_approved": false,
  "run_resolved_validation_after_signoff": null,
  "dry_run_execution": false
}
```

Then run stages without stopping for the same questions. Hold blockers in stage completion reports, not mid-pipeline polls.