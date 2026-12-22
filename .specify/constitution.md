# Universal Agentic QA — Constitution

Version: 1.0.0

These principles govern every QA workflow in this repository. They are product-agnostic; project specifics live only in `.specify/qa-profile.yml` and `.specify/domains/*.yml`.

## 1. Specification-driven development (SDD)

- Requirements are the source of truth until evidence proves otherwise.
- Every test artifact traces to a requirement id (`FR-*`, `SC-*`, `US-*`, or project-defined prefixes).
- Ambiguity is recorded as a **gap** or **difference**, never silently assumed.

## 2. Evidence over memory

- Observable claims cite an evidence id (`E-###`) in `evidence/ledger.json` with source, locator, and read timestamp.
- Live product state, designs, specs, code, and execution logs outweigh prior knowledge.

## 3. Read-only by default on external systems

- Jira, Confluence, Figma, Git hosting, and CI are **read** unless the runner explicitly approves a write (e.g. posting a comment).
- Never create or edit tracker issues without explicit user instruction.

## 4. Human gates for irreversible or high-impact decisions

- Scope, risk acceptance, difference resolution, and sign-off require runner confirmation (use your platform's structured-question tool when available, otherwise ask in chat).
- Automation suggests; the runner decides on taxonomy, phase, and release posture.

## 5. Risk-first, breadth-second

- Code and requirement changes drive focused checks before exhaustive scenario matrices.
- Confirmed defects are reported before broad exploratory testing.

## 6. Agentic applications

- Non-deterministic outputs use eval criteria (rubrics, constraints, golden-set sampling), not single expected strings.
- Record model/prompt/version, seeds where applicable, and failure exemplars for regression.

## 7. Portability

- No hardcoded organization URLs, product names, or tool paths in skills.
- Resolve hosts, keys, and integrations from `qa-profile.yml` and the active domain file.