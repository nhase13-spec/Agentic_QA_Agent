# Universal Agentic QA Agent

## What it is

A **prompt and skill pack** for Claude Code, Cursor, GitHub Copilot, Codex and other agents, not a standalone executable service. Fourteen `uaqa-*` skills, a constitution, YAML profiles/domains, JSON schemas, and Python helpers (~500 lines) define a **spec-driven QA pipeline**: intake → gaps → sources → review → plan/RTM → cases → regression → agentic evals → run → investigate → sign-off → optional bridge to a **post-fix validation** skill you install separately.

The LLM follows the markdown instructions; Python handles paths, progress (`qa_flow.py`), and schema validation (`validate_artifacts.py`).

## Capabilities

| Capability | Skill | Primary artifacts |
|------------|--------|-------------------|
| Tool preflight & scope | `uaqa-intake` | `preflight/status.json`, `checklists/intake-complete.json` |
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

```bash
git clone https://github.com/nhase13-spec/Agentic_QA_Agent.git
cd Agentic_QA_Agent
pip install -r scripts/python/requirements.txt
cp .specify/qa-profile.template.yml .specify/qa-profile.yml
# edit qa-profile.yml

python3 scripts/python/setup_qa_feature.py --name my-feature --domain general
```

Windows: use `py -3` instead of `python3` if needed.

In Claude Code or Cursor Agent chat (in Copilot, say "Run stage uaqa-orchestrator"):

```text
/uaqa-orchestrator
PROJ-123 validation for the payments API — Phase B, PR #42
```

Progress: `/uaqa-next`

## Example outputs

See **`examples/demo-checkout/`** for a complete sample feature, including an agentic eval (validated in CI with `--strict`).

Live work stays under **`specs/`** (gitignored) so ticket data is not pushed by default. For an audit trail, archive `signoff/package.md`, `signoff/metadata.json`, and `execution/summary.json` to your wiki, artifact store, or a dedicated, non-ignored folder such as `audit/<release>/` (keep it separate from `examples/`) when sign-off completes.

## Portability

One copy of the skills lives in `.claude/skills/`, which Claude Code reads natively and Cursor and VS Code Copilot load for compatibility. Details, install commands, and the generic playbook are in **[PORTABILITY.md](PORTABILITY.md)**.

| Environment | Skills | Instructions |
|-------------|--------|--------------|
| **Claude Code** | `.claude/skills/` | `CLAUDE.md` |
| **Cursor** | `.claude/skills/` (or install to `.cursor/skills/`) | `.cursor/rules/`, `AGENTS.md` |
| **GitHub Copilot** | `.claude/skills/` (or install to `.github/skills/`) | `.github/copilot-instructions.md` |
| **Codex** | install to `.agents/skills/` | `AGENTS.md` |
| **Anything else** | none | attach `docs/generic-playbook.md` |

```bash
python3 scripts/python/install_skills.py --target claude,copilot --with-runtime --project-root /path/to/project
python3 scripts/python/build_playbook.py --check
```

## Per-team customization

| File | Purpose |
|------|---------|
| `.specify/qa-profile.yml` | Issue tracker URLs, Figma MCP namespace, `bridge_after_signoff_skill` |
| `.specify/domains/*.yml` | `required_tools`, `scenario_prefixes`, `extensions.resolved_validation_skill` |

**Phase A/B/C** is authoritative in **`kickoff.json`** (not duplicated in `feature.json`).

### Post-fix validation bridge

Set `bridge_after_signoff_skill` or `extensions.resolved_validation_skill` to the skill **name** you already installed (e.g. your org's issues-validation pack). UAQA ends at sign-off; that skill owns tracker writes.

## Scripts

```bash
python3 scripts/python/check_prerequisites.py --paths-only --json
python3 scripts/python/qa_flow.py next --json
python3 scripts/python/validate_artifacts.py --feature-dir specs/001-my-feature
python3 scripts/python/validate_artifacts.py --feature-dir specs/001-my-feature --strict --warnings-as-errors
python3 -m unittest discover -s scripts/python/tests -v
```

`validate_artifacts.py` checks JSON Schemas, then cross-artifact consistency: rollup vs case outcomes, evidence files exist (paths, URLs or ledger ids), RTM/case/scenario/ledger references, RTM status vs execution outcome, and agentic sample counts vs `sample_size` and outcome. Flags: `--strict` (required files must exist; the optional agentic phase is excluded), `--warnings-as-errors`, `--schema-only` (skip consistency).

## CI

GitHub Actions runs unit tests, validates `examples/demo-checkout` with `--strict --warnings-as-errors`, and checks that `docs/generic-playbook.md` is current.

## License

[MIT](LICENSE)