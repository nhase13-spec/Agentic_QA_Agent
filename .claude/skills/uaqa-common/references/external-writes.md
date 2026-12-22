# External writes (draft-then-approve)

Applies to `uaqa-investigate`, `uaqa-signoff`, and any skill that touches the issue tracker or wiki.

## Rules

1. **No write before approval.** Produce drafts under `{FEATURE_DIR}/signoff/drafts/` or `execution/drafts/` first; show the report; write only rows the runner approves.
2. **One comment at a time.** Post a single comment (or field update); read back; run duplicate/repeat check against existing comments before posting another.
3. **Never retry a failed post.** On MCP/API failure, skip that write, record `NEEDS_HUMAN` in `execution/summary.json` or sign-off notes, and continue.
4. **Draft paths**
   - `execution/drafts/comment-{ticket}.md` — proposed issue comment
   - `execution/drafts/issue-{id}.md` — proposed new issue body
   - `signoff/drafts/tracker-updates.json` — approved list: `{ "writes": [{ "kind": "comment", "ticket": "", "body_path": "" }] }`
5. After approval, executor marks each row `posted` or `failed` with timestamp; do not repost unchanged text.

## Product-specific validation

When `resolved_validation_skill` is set on the domain (or `bridge_after_signoff_skill` in `qa-profile.yml`), **do not** duplicate that skill's Jira rules here. Run `/uaqa-bridge` and invoke the named skill for Gate 1-style writes.