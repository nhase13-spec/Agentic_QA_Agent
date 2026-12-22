# Universal Agentic QA Agent for Cursor

An **SDD (specification-driven)** QA skill pack and artifact layout you can drop into any repository. It generalizes patterns from enterprise speckit QA workflows without hardcoding a single product or organization.

## Capabilities

| Capability | Skill | Primary artifacts |
|------------|--------|-------------------|
| Tool preflight & scope | `uaqa-intake` | `preflight/status.json`, `spec.md` |
| Figma / UX review | `uaqa-intake --only FIG` | `design/ux-*.json` |
| Requirement gap analysis | `uaqa-analyze` | `analysis/gaps.json` |
| Multi-source requirements | `uaqa-sources` | `sources/parsed.json` |
| Spec & PR risk review | `uaqa-review` | `analysis/risks.json` |
| Test plan & RTM | `uaqa-plan` | `test-plan.md`, `traceability/rtm.csv` |
| Scenarios & cases | `uaqa-checklist` | `checklists/scenarios.json`, `test-cases/cases.json` |
| Regression impact | `uaqa-regression` | `analysis/regression-impact.md` |
| Agentic AI testing | `uaqa-agentic` | `test-cases/agentic-eval.json` |
| Execution | `uaqa-run` | `execution/summary.json` |
| Defect analysis | `uaqa-investigate` | `execution/investigation-*.md` |
| Sign-off | `uaqa-signoff` | `signoff/package.md` |
| Post-fix validation bridge | `uaqa-bridge` | `signoff/bridge-handoff.md` |

## Quick start

```powershell
cd D:\AI\Agentic_QA_Agent
copy .specify\qa-profile.template.yml .specify\qa-profile.yml
# Edit qa-profile.yml for your Jira host, Figma MCP namespace, etc.

py -3 scripts\python\setup_qa_feature.py --name my-feature --domain general
```

Open this folder in Cursor, then chat:

```text
/uaqa-orchestrator
PROJ-123 validation for the payments API — Phase B, PR #42
```

Progress anytime:

```text
/uaqa-next
```

## Project layout

```text
.specify/           # Constitution, profile, domains, templates, workflows
.cursor/skills/     # uaqa-* Agent Skills (version with this repo)
scripts/python/     # Path resolution, feature bootstrap, flow helper
specs/              # Per-feature QA folders (created at runtime)
```

## Per-team customization

| File | Purpose |
|------|---------|
| `.specify/qa-profile.yml` | Issue tracker URLs, feature paths, gate names |
| `.specify/domains/*.yml` | Required MCP tools, scenario prefixes, platforms |
| `.specify/domains/_template.yml` | Copy for new domains |

No skill files should be edited for a new product — only YAML and optional extension skills referenced from domain `extensions`.

### Bridge to agentic-issues-validation

1. In `qa-profile.yml`: `bridge_after_signoff_skill: agentic-issues-validation`
2. Or in your domain YAML: `extensions.resolved_validation_skill: agentic-issues-validation` (see `domains/issues-validation.example.yml`)
3. Run UAQA through `/uaqa-signoff`, then `/uaqa-bridge` — it writes `signoff/bridge-handoff.md` and tells you how to invoke AIV.

Execution results use neutral outcomes (`PASS`, `FAIL`, `WAITING`, …) in `execution/summary.json` (see `.specify/contracts/execution-summary.schema.json`). Jira comments still follow AIV's rules when you run that skill.

## Relationship to Fusion speckit QA

If you use **fusion-qa-speckit**, keep that pack for Fusion-specific scripts (Xray, Fusion MCP, workspace sync). This repository is the **portable core**: same SDD gates and artifacts, neutral naming, minimal Python deps.

## Scripts

```powershell
py -3 scripts\python\check_prerequisites.py --paths-only --json
py -3 scripts\python\qa_flow.py next --json
```

## License

Use and adapt within your organization; constitution and templates are intentionally unencumbered for internal forks.