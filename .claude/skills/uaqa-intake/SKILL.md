---
name: uaqa-intake
description: >-
  Step 1 Universal Agentic QA — preflight MCP tools, define scope in spec.md, optional
  Figma UX review. Use for /uaqa-intake or uaqa intake preflight scope figma.
---

## User Input

```text
$ARGUMENTS
```

Parts: `--only PRE` | `INT` | `FIG` (comma-separated). Default: all in order.

Read [safety-and-profile.md](../uaqa-common/references/safety-and-profile.md) first.

## PRE — Check tools

1. Resolve paths; load `.specify/domains/{domain}.yml` → `required_tools`.
2. For each tool id, check whether that MCP server or connector is available in this session; it is connected if it exposes at least one tool. How to list them depends on the platform (Cursor: `GetDynamicTools` with `{ "namespace": "<id>" }`; Claude Code: `/mcp`; Copilot: the tools picker). If the platform cannot list tools, ask the runner and record the answer in `notes`.
3. Write `{FEATURE_DIR}/preflight/status.json`: `ready` is true iff every `required: true` tool is connected.
4. If not ready: print fix steps and **stop** (G0).

## INT — Define scope

1. Require `ready: true`.
2. If folder empty: `setup_qa_feature.py` with `--ticket` or `--name` from arguments.
3. Gather work item (if key in profile pattern): issue tracker MCP **read only**; fill `spec.md` from template.
4. Phase: from `kickoff.json` if present; else ask runner A (spec), B (PR open), C (merged). PR status overrides lagging issue status when both exist.
5. Write `checklists/requirements-quality.md` (completeness: stories, FR, SC, design links, acceptance format).
6. Write `checklists/intake-complete.json`: `{"complete": true, "completed_at": "<iso>"}` — required for progress (`qa_flow.py`).
7. Never create/edit issues without explicit approval (drafts only per `external-writes.md`).

## FIG — Figma / UX (optional)

Skip when runner says API-only or no design URL.

1. Read Figma URL from `spec.md` or ticket. Use the Figma MCP namespace from `qa-profile.yml` (`integrations.design.mcp_namespace`) and `get_figma_data` (or your server's equivalent).
2. List UX surfaces: labels, flows, states, errors, a11y notes → `design/ux-inventory.md`.
3. Compare to existing product behavior using code/wiki/runner screenshots only with evidence ids in `evidence/ledger.json`.
4. Open inconsistencies → `design/ux-findings.json`; **ask runner** to follow design, follow product, or escalate.
5. UI test points → `design/ux-test-points.json` for checklist stage.

## Completion report

Paths, G0 status, phase, readiness for `/uaqa-analyze`.