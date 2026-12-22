<div align="center">

```
██╗   ██╗ █████╗  ██████╗  █████╗ 
██║   ██║██╔══██╗██╔═══██╗██╔══██╗
██║   ██║███████║██║   ██║███████║
██║   ██║██╔══██║██║▄▄ ██║██╔══██║
╚██████╔╝██║  ██║╚██████╔╝██║  ██║
 ╚═════╝ ╚═╝  ╚═╝ ╚══▀▀═╝ ╚═╝  ╚═╝
```

### Universal Agentic QA Agent

**Spec-driven QA for AI coding agents** — requirements, traceability, test design, evidence, and sign-off, in files your team (and CI) can validate.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](scripts/python/requirements.txt)
[![CI](https://img.shields.io/github/actions/workflow/status/nhase13-spec/Agentic_QA_Agent/ci.yml?branch=main&label=CI)](https://github.com/nhase13-spec/Agentic_QA_Agent/actions)

[Quick start](#quick-start) · [Pipeline](#the-pipeline) · [Example](#example-feature) · [Portability](PORTABILITY.md) · [Compare to execution-first boilerplates](#not-a-playwright-framework)

</div>

---

## What this is (and is not)

| | |
|---|---|
| **It is** | A **skill pack + artifact layout** for [Claude Code](https://docs.anthropic.com/en/docs/claude-code), [Cursor](https://cursor.com), [GitHub Copilot](https://github.com/features/copilot), [Codex](https://developers.openai.com/codex/), and other agents that follow [Agent Skills](https://agentskills.io)-style `SKILL.md` files. |
| **It is not** | A test runner, a TMS, or a Playwright framework. The agent reads the skills; **Python helpers** (≈1.3k LOC, excluding tests) resolve paths, suggest the next stage, and **validate** your JSON/RTM pack. |

**14 `uaqa-*` skills** · **constitution & gates** · **JSON schemas** · **strict validator** (demo feature checked in CI) · optional [**post-fix bridge**](docs/post-fix-bridge.md)

---

## The pipeline

```mermaid
flowchart LR
  intake[intake] --> analyze[analyze]
  analyze --> sources[sources]
  sources --> review[review]
  review --> plan[plan + RTM]
  plan --> checklist[cases]
  checklist --> regression[regression]
  regression --> agentic[agentic evals]
  agentic --> run[run]
  run --> signoff[signoff]
  signoff --> bridge[bridge optional]
```

| Stage | Invoke | You get |
|-------|--------|---------|
| Tools & scope | `/uaqa-intake` | `spec.md`, `intake-complete.json` |
| Gap analysis | `/uaqa-analyze` | `analysis/gaps.json` |
| Sources & drift | `/uaqa-sources` | `sources/parsed.json` |
| Spec + change risk | `/uaqa-review` | `analysis/risks.json` |
| Plan & traceability | `/uaqa-plan` | `test-plan.md`, `traceability/rtm.csv` |
| Scenarios & cases | `/uaqa-checklist` | `scenarios.json`, `cases.json` |
| Regression impact | `/uaqa-regression` | `regression-impact.md` |
| LLM / agent evals | `/uaqa-agentic` | `agentic-eval.json`, rubrics |
| Execution evidence | `/uaqa-run` | `execution/summary.json`, `execution/agentic/results.json` |
| Failure triage | `/uaqa-investigate` | `investigation-*.md` |
| Sign-off | `/uaqa-signoff` | `signoff/package.md` |
| Handoff | `/uaqa-bridge` | [`bridge-handoff.md`](docs/post-fix-bridge.md) → your validation skill |

**Progress anytime:** `/uaqa-next` (or `python3 scripts/python/qa_flow.py next --json`).

---

## Quick start

```bash
git clone https://github.com/nhase13-spec/Agentic_QA_Agent.git
cd Agentic_QA_Agent
pip install -r scripts/python/requirements.txt
cp .specify/qa-profile.template.yml .specify/qa-profile.yml
# edit hosts, MCP namespaces, optional bridge skill name

python3 scripts/python/setup_qa_feature.py --name my-feature --domain general
```

On Windows, use `py -3` instead of `python3`.

**In the agent** — Cursor, Claude Code, or **VS Code Copilot** chat: `/uaqa-orchestrator` (skills as slash commands when installed). Copilot CLI or other surfaces: ask *“Run stage uaqa-orchestrator.”*

```text
/uaqa-orchestrator
PROJ-123 — Phase B, PR #42. Payments API validation.
```

Use **`continuous mode`** in the same message for fewer pauses; the agent still stops on blockers and before external writes.

---

## Example feature

[`examples/demo-checkout/`](examples/demo-checkout/) is a **fictional** checkout API (`PROJ-2048`) with a full, **internally consistent** artifact set — including **agentic evals** (`AEV-*`) and sample run files.

The same command CI uses locally:

```bash
python3 scripts/python/validate_artifacts.py \
  --feature-dir examples/demo-checkout --strict --warnings-as-errors
```

See the [CI workflow](https://github.com/nhase13-spec/Agentic_QA_Agent/actions) for the latest run.

Your real work lives under **`specs/`** (gitignored). Archive finished sign-off to `audit/<release>/` or your wiki when you need a versioned audit trail.

---

## Why teams use this

- **SDD-first** — FR/SC trace to cases and RTM; gaps and differences are recorded, not assumed.
- **Evidence discipline** — ledger ids, no fabricated PASS/FAIL without proof paths.
- **Agentic apps** — rubrics, `must_not`, sample files checked against `sample_size`.
- **Portable** — no product baked in; configure `.specify/qa-profile.yml` and domain YAML.
- **CI-enforced** — matrix on Ubuntu, macOS, and Windows (Python 3.10 & 3.12): unit tests, strict example validation, playbook drift check.

Full tool matrix and install into other repos: **[PORTABILITY.md](PORTABILITY.md)** · generic single-file playbook: `python3 scripts/python/build_playbook.py`

---

## Customize per team

| File | Purpose |
|------|---------|
| `.specify/qa-profile.yml` | Issue tracker, Figma MCP, `bridge_after_signoff_skill` |
| `.specify/domains/*.yml` | Tools, scenario prefixes, `extensions.resolved_validation_skill` |
| `kickoff.json` | **Phase A/B/C** (authoritative) |

Post-fix handoff after sign-off: **[docs/post-fix-bridge.md](docs/post-fix-bridge.md)**

---

## Scripts cheatsheet

```bash
python3 scripts/python/qa_flow.py next --json
python3 scripts/python/validate_artifacts.py --feature-dir specs/YOUR-FEATURE --strict --warnings-as-errors
python3 -m unittest discover -s scripts/python/tests -v
python3 scripts/python/install_skills.py --target claude,cursor --with-runtime --project-root /path/to/app
```

Validator flags: `--strict` · `--warnings-as-errors` · `--schema-only`

---

## Not a Playwright framework

If you need **browser automation, KATA tests, and Jira/Xray sync**, use an execution-first boilerplate (e.g. [agentic-qa-boilerplate](https://github.com/upex-galaxy/agentic-qa-boilerplate)) **alongside** or **after** UAQA.

**UAQA owns the spec pack; they own the runners.** Many teams run UAQA for story/PR QA, then automate elsewhere.

---

## License

[MIT](LICENSE) · use, fork, and adapt freely.