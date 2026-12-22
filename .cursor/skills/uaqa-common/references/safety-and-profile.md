# External tools and profile

## Load configuration (every skill)

1. Resolve `REPO_ROOT` via `py -3 scripts/python/check_prerequisites.py --paths-only --json`.
2. Read `.specify/qa-profile.yml` if present; else `.specify/qa-profile.template.yml` for defaults only (tell the runner to copy the template).
3. Load domain: `args.domain` → `feature.json` → `.specify/init-options.json` → ask runner to pick from `.specify/domains/*.yml` (never invent a domain).

## Bridge skills

- Profile: `bridge_after_signoff_skill` in `.specify/qa-profile.yml`
- Domain: `extensions.resolved_validation_skill` in `.specify/domains/{id}.yml` (overrides profile when non-empty)
- Handoff skill: `/uaqa-bridge` → invokes the configured skill by name (e.g. `agentic-issues-validation`)

## Safety

- **Read-only** on issue tracker, wiki, Figma, and VCS unless the runner explicitly requests a write.
- Draft-then-approve: see `external-writes.md`.
- **Never** store secrets in the repo; use environment variables and MCP auth.
- Cite evidence in `evidence/ledger.json` before claiming product or design behavior.

## Preflight gate (G0)

Do not run intake or later stages if `{FEATURE_DIR}/preflight/status.json` has `"ready": false` for required tools in the active domain file.

## Script invocation (Windows / cross-platform)

```text
py -3 scripts/python/<script>.py [args]
```

Use `python3` on macOS/Linux when `py` is unavailable.