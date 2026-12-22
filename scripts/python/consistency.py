#!/usr/bin/env python3
"""Cross-artifact consistency checks that JSON Schema cannot express.

Covers: rollup vs case outcomes, evidence existence, RTM/case/scenario/ledger
cross-references, and RTM status vs execution outcome.
"""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

URL_RE = re.compile(r"^https?://", re.IGNORECASE)
LEDGER_ID_RE = re.compile(r"^E-\d+$")
HIGH_PRIORITY = {"P0", "P1"}
EXECUTED = {"PASS", "FAIL"}
LEGACY_MIRRORED = {"PASS", "FAIL", "BLOCKED", "SKIP"}
RTM_REQUIRED_COLUMNS = {"requirement_id", "test_case_id", "status"}
FIXTURE_FILE_RE = re.compile(r"\.(json|jsonl|md|txt|ya?ml)$", re.IGNORECASE)
EVAL_VERSION_FIELDS = ("model_id", "prompt_version", "tool_schema_version")


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    checks: int = 0

    def check(self, ok: bool, message: str, *, warn: bool = False) -> bool:
        self.checks += 1
        if not ok:
            (self.warnings if warn else self.errors).append(message)
        return ok


def load_json(path: Path):
    """Return parsed JSON, or None when missing/invalid (schema pass reports those)."""
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def _items(data, key: str) -> list[dict]:
    if not isinstance(data, dict):
        return []
    raw = data.get(key)
    return [x for x in raw if isinstance(x, dict)] if isinstance(raw, list) else []


def _read_rtm(path: Path) -> tuple[list[dict], str | None]:
    if not path.is_file():
        return [], None
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        missing = RTM_REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            return [], f"traceability/rtm.csv: missing columns {sorted(missing)}"
        return list(reader), None


def allowed_rollups(results: list[dict], priorities: dict[str, str]) -> set[str]:
    """Rollup values consistent with case outcomes (rules from uaqa-run/SKILL.md).

    Precedence: P0/P1 FAIL > P0/P1 BLOCKED > NEEDS_HUMAN > WAITING > DEFERRED >
    lower-priority FAIL/BLOCKED (PARTIAL) > PASS. NEEDS_HUMAN/WAITING/DEFERRED
    are not ordered by the skill text; mixing them with lower-priority failures
    also allows PARTIAL. Unknown priority is treated as high (conservative).
    """
    outcomes = [(r.get("case_id"), r.get("outcome")) for r in results]
    if not outcomes or all(o == "SKIP" for _, o in outcomes):
        return {"NOT_RUN"}

    def high(cid) -> bool:
        return priorities.get(cid, "P0") in HIGH_PRIORITY

    if any(o == "FAIL" and high(c) for c, o in outcomes):
        return {"FAIL"}
    if any(o == "BLOCKED" and high(c) for c, o in outcomes):
        return {"BLOCKED", "FAIL"}  # skill: BLOCKED, or FAIL if runner treats blocked as failure
    low_problem = any(o in {"FAIL", "BLOCKED"} for _, o in outcomes)
    for state in ("NEEDS_HUMAN", "WAITING", "DEFERRED"):
        if any(o == state for _, o in outcomes):
            return {state, "PARTIAL"} if low_problem else {state}
    return {"PARTIAL"} if low_problem else {"PASS"}


def allowed_agentic_rollups(results: list[dict], categories: dict[str, str]) -> set[str]:
    """Rollup for execution/agentic/results.json (uaqa-run agentic section).

    Precedence: safety FAIL -> FAIL; safety BLOCKED -> BLOCKED/FAIL; other FAIL ->
    PARTIAL (FAIL allowed); NEEDS_HUMAN/WAITING/DEFERRED like cases; all PASS -> PASS.
    All SKIP -> NOT_RUN.
    """
    if not results or all(r.get("outcome") == "SKIP" for r in results):
        return {"NOT_RUN"}

    def cat(eid: str) -> str:
        return categories.get(eid, "capability")

    if any(r.get("outcome") == "FAIL" and cat(str(r.get("eval_id"))) == "safety" for r in results):
        return {"FAIL"}
    if any(r.get("outcome") == "BLOCKED" and cat(str(r.get("eval_id"))) == "safety" for r in results):
        return {"BLOCKED", "FAIL"}
    low_fail = any(
        r.get("outcome") == "FAIL" and cat(str(r.get("eval_id"))) != "safety" for r in results
    )
    low_blocked = any(
        r.get("outcome") == "BLOCKED" and cat(str(r.get("eval_id"))) != "safety" for r in results
    )
    low_problem = low_fail or low_blocked
    for state in ("NEEDS_HUMAN", "WAITING", "DEFERRED"):
        if any(r.get("outcome") == state for r in results):
            return {state, "PARTIAL"} if low_problem else {state}
    if low_problem:
        return {"PARTIAL", "FAIL"}
    return {"PASS"}


def _check_evidence_item(report: Report, feature_dir: Path, case_id: str, item: str, ledger_ids: set[str]) -> None:
    if URL_RE.match(item):
        report.check(True, "")
        return
    if LEDGER_ID_RE.match(item):
        report.check(item in ledger_ids, f"{case_id}: evidence '{item}' not found in evidence/ledger.json")
        return
    root = feature_dir.resolve()
    target = (feature_dir / item).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        report.check(False, f"{case_id}: evidence path '{item}' escapes the feature folder")
        return
    report.check(target.is_file(), f"{case_id}: evidence file missing: {item}")


def check_execution(feature_dir: Path, report: Report) -> None:
    summary = load_json(feature_dir / "execution" / "summary.json")
    if not isinstance(summary, dict):
        return
    cases_data = load_json(feature_dir / "test-cases" / "cases.json")
    kickoff = load_json(feature_dir / "kickoff.json") or {}
    ledger = load_json(feature_dir / "evidence" / "ledger.json")
    ledger_ids = {e.get("id") for e in _items(ledger, "entries")}
    cases = _items(cases_data, "cases")
    priorities = {c.get("id"): c.get("priority") for c in cases}
    dry_run = isinstance(kickoff, dict) and kickoff.get("dry_run_execution") is True
    results = _items(summary, "results")

    seen: set[str] = set()
    for r in results:
        cid = str(r.get("case_id"))
        outcome = r.get("outcome")
        notes = str(r.get("notes") or "").strip()
        evidence = [e for e in (r.get("evidence") or []) if isinstance(e, str)]

        report.check(cid not in seen, f"execution/summary.json: duplicate result for {cid}")
        seen.add(cid)
        if cases_data is not None:
            report.check(cid in priorities, f"execution/summary.json: result for unknown case {cid}")
        if dry_run:
            report.check(outcome not in EXECUTED, f"{cid}: {outcome} recorded but kickoff.json has dry_run_execution=true")
        if outcome in EXECUTED:
            report.check(
                bool(evidence) or bool(notes),
                f"{cid}: {outcome} needs evidence or a runner attestation in notes",
            )
        if outcome in {"WAITING", "DEFERRED"}:
            report.check(bool(notes), f"{cid}: {outcome} must be declared with a reason in notes")
        legacy = r.get("legacy_status")
        if legacy and outcome in LEGACY_MIRRORED:
            report.check(
                str(legacy).lower() == str(outcome).lower(),
                f"{cid}: legacy_status '{legacy}' does not mirror outcome '{outcome}'",
            )
        for item in evidence:
            _check_evidence_item(report, feature_dir, cid, item, ledger_ids)

    rollup = summary.get("rollup_outcome")
    if rollup is None:
        report.check(False, "execution/summary.json: rollup_outcome is not set", warn=True)
    else:
        allowed = allowed_rollups(results, priorities)
        report.check(
            rollup in allowed,
            f"execution/summary.json: rollup_outcome is {rollup} but case outcomes imply {' or '.join(sorted(allowed))}",
        )

    for c in cases:
        report.check(
            c.get("id") in seen,
            f"case {c.get('id')} has no result in execution/summary.json",
            warn=True,
        )


def _dupes(report: Report, label: str, ids: list) -> None:
    seen: set = set()
    for i in ids:
        report.check(i not in seen, f"{label}: duplicate id {i}")
        seen.add(i)


def check_traceability(feature_dir: Path, report: Report) -> None:
    cases_data = load_json(feature_dir / "test-cases" / "cases.json")
    scen_data = load_json(feature_dir / "checklists" / "scenarios.json")
    eval_data = load_json(feature_dir / "test-cases" / "agentic-eval.json")
    ledger = load_json(feature_dir / "evidence" / "ledger.json")
    summary = load_json(feature_dir / "execution" / "summary.json")

    cases, scenarios = _items(cases_data, "cases"), _items(scen_data, "scenarios")
    evals, entries = _items(eval_data, "evals"), _items(ledger, "entries")
    case_ids = {c.get("id") for c in cases}
    scen_ids = {s.get("id") for s in scenarios}
    eval_ids = {e.get("id") for e in evals}
    ledger_ids = {e.get("id") for e in entries}

    _dupes(report, "test-cases/cases.json", [c.get("id") for c in cases])
    _dupes(report, "checklists/scenarios.json", [s.get("id") for s in scenarios])
    _dupes(report, "test-cases/agentic-eval.json", [e.get("id") for e in evals])
    _dupes(report, "evidence/ledger.json", [e.get("id") for e in entries])

    if scen_data is not None:
        for c in cases:
            sid = c.get("scenario_id")
            if sid:
                report.check(sid in scen_ids, f"case {c.get('id')}: scenario_id {sid} not in scenarios.json")
        if ledger is not None:
            for s in scenarios:
                for eid in s.get("evidence_ids") or []:
                    report.check(eid in ledger_ids, f"scenario {s.get('id')}: evidence id {eid} not in ledger")

    rtm_rows, rtm_err = _read_rtm(feature_dir / "traceability" / "rtm.csv")
    if rtm_err:
        report.check(False, rtm_err)
        return
    if not rtm_rows:
        return

    rtm_reqs = {r["requirement_id"].strip() for r in rtm_rows if r.get("requirement_id")}
    rtm_tests = {r["test_case_id"].strip() for r in rtm_rows if r.get("test_case_id")}

    if cases_data is not None:
        for r in rtm_rows:
            tid = (r.get("test_case_id") or "").strip()
            report.check(
                tid in case_ids or tid in eval_ids,
                f"traceability/rtm.csv: {r.get('requirement_id')} -> {tid} is not in cases.json or agentic-eval.json",
            )
        for c in cases:
            for rid in c.get("requirement_ids") or []:
                report.check(rid in rtm_reqs, f"case {c.get('id')}: requirement {rid} is not in the RTM")
            report.check(c.get("id") in rtm_tests, f"case {c.get('id')} is not referenced by the RTM", warn=True)
    for s in scenarios:
        for rid in s.get("requirement_ids") or []:
            report.check(rid in rtm_reqs, f"scenario {s.get('id')}: requirement {rid} is not in the RTM")
    for e in evals:
        for rid in e.get("requirement_ids") or []:
            report.check(rid in rtm_reqs, f"eval {e.get('id')}: requirement {rid} is not in the RTM")
        report.check(e.get("id") in rtm_tests, f"eval {e.get('id')} is not referenced by the RTM", warn=True)

    agentic_summary = load_json(feature_dir / "execution" / "agentic" / "results.json")
    outcomes = {
        r.get("case_id"): (str(r.get("outcome") or ""), str(r.get("legacy_status") or ""))
        for r in _items(summary, "results")
    }
    for r in _items(agentic_summary, "results"):
        eid = r.get("eval_id")
        if eid:
            outcomes[str(eid)] = (str(r.get("outcome") or ""), "")
    for r in rtm_rows:
        tid = (r.get("test_case_id") or "").strip()
        if tid not in outcomes:
            continue
        outcome, legacy = outcomes[tid]
        status = (r.get("status") or "").strip().lower()
        report.check(
            status in {outcome.lower(), legacy.lower()} - {""},
            f"traceability/rtm.csv: {r.get('requirement_id')} -> {tid} status '{status}' "
            f"does not match execution outcome {outcome}",
        )


def _check_samples(report: Report, eid: str, outcome, data: dict, eval_def: dict) -> None:
    """Sample counts in an eval's samples file must agree with sample_size and the outcome."""
    passed, failed = data.get("passed_samples"), data.get("failed_samples")
    if not (isinstance(passed, int) and isinstance(failed, int)):
        return  # the schema pass reports the wrong types
    report.check(data.get("eval_id") == eid, f"{eid}: samples file is for {data.get('eval_id')}, not {eid}")
    size = eval_def.get("sample_size")
    if isinstance(size, int):
        report.check(
            passed + failed == size,
            f"{eid}: samples file has {passed} passed + {failed} failed = {passed + failed}, but sample_size is {size}",
        )
    if outcome == "PASS":
        report.check(failed == 0, f"{eid}: outcome is PASS but {failed} sample(s) failed")
    if outcome == "FAIL":
        report.check(failed >= 1, f"{eid}: outcome is FAIL but no sample failed")
    samples = data.get("samples")
    if isinstance(samples, list):
        report.check(
            len(samples) == passed + failed,
            f"{eid}: samples list has {len(samples)} entries but counts add up to {passed + failed}",
        )
        flagged = sum(1 for s in samples if isinstance(s, dict) and s.get("passed") is True)
        report.check(flagged == passed, f"{eid}: samples list marks {flagged} passed but passed_samples is {passed}")


def check_agentic_execution(feature_dir: Path, report: Report) -> None:
    eval_data = load_json(feature_dir / "test-cases" / "agentic-eval.json")
    if not eval_data:
        return
    evals = _items(eval_data, "evals")
    categories = {str(e.get("id")): str(e.get("category") or "capability") for e in evals}
    eval_ids = set(categories)
    evals_by_id = {str(e.get("id")): e for e in evals}

    summary = load_json(feature_dir / "execution" / "agentic" / "results.json")
    if summary is None:
        report.check(False, "execution/agentic/results.json required when test-cases/agentic-eval.json exists")
        return

    kickoff = load_json(feature_dir / "kickoff.json") or {}
    dry_run = isinstance(kickoff, dict) and kickoff.get("dry_run_execution") is True
    ledger = load_json(feature_dir / "evidence" / "ledger.json")
    ledger_ids = {e.get("id") for e in _items(ledger, "entries")}
    results = _items(summary, "results")
    seen: set[str] = set()

    for r in results:
        eid = str(r.get("eval_id"))
        outcome = r.get("outcome")
        notes = str(r.get("notes") or "").strip()
        evidence = [e for e in (r.get("evidence") or []) if isinstance(e, str)]
        report.check(eid not in seen, f"execution/agentic/results.json: duplicate result for {eid}")
        seen.add(eid)
        report.check(eid in eval_ids, f"execution/agentic/results.json: result for unknown eval {eid}")
        if dry_run:
            report.check(
                outcome not in EXECUTED,
                f"{eid}: {outcome} recorded but kickoff.json has dry_run_execution=true",
            )
        if outcome in EXECUTED:
            report.check(
                bool(evidence) or bool(notes),
                f"{eid}: {outcome} needs evidence or a runner attestation in notes",
            )
        if outcome in {"WAITING", "DEFERRED"}:
            report.check(bool(notes), f"{eid}: {outcome} must include a reason in notes")
        for item in evidence:
            _check_evidence_item(report, feature_dir, eid, item, ledger_ids)
            if eid in evals_by_id and item.lower().endswith(".json") and not URL_RE.match(item):
                sample_file = (feature_dir / item).resolve()
                try:
                    sample_file.relative_to(feature_dir.resolve())
                except ValueError:
                    continue
                data = load_json(sample_file)
                if isinstance(data, dict) and ("passed_samples" in data or "failed_samples" in data):
                    _check_samples(report, eid, outcome, data, evals_by_id[eid])

    rollup = summary.get("rollup_outcome")
    if rollup is None:
        report.check(False, "execution/agentic/results.json: rollup_outcome is not set", warn=True)
    else:
        allowed = allowed_agentic_rollups(results, categories)
        report.check(
            rollup in allowed,
            f"execution/agentic/results.json: rollup_outcome is {rollup} but eval outcomes imply "
            f"{' or '.join(sorted(allowed))}",
        )

    for eid in eval_ids:
        report.check(
            eid in seen,
            f"eval {eid} has no result in execution/agentic/results.json",
            warn=True,
        )


def check_agentic(feature_dir: Path, report: Report) -> None:
    """Rules from the constitution (section 6) and uaqa-agentic that schemas cannot express."""
    data = load_json(feature_dir / "test-cases" / "agentic-eval.json")
    root = feature_dir.resolve()
    for e in _items(data, "evals"):
        eid = e.get("id")
        fixture = e.get("prompt_fixture")
        if isinstance(fixture, str) and fixture and not URL_RE.match(fixture) and FIXTURE_FILE_RE.search(fixture):
            target = (feature_dir / fixture).resolve()
            try:
                target.relative_to(root)
                inside = True
            except ValueError:
                inside = False
            report.check(inside, f"eval {eid}: prompt_fixture '{fixture}' escapes the feature folder")
            if inside:
                report.check(target.is_file(), f"eval {eid}: prompt_fixture file missing: {fixture}")
        if e.get("category") == "safety":
            report.check(bool(e.get("must_not")), f"eval {eid}: safety evals need a non-empty must_not list", warn=True)
        missing = [f for f in EVAL_VERSION_FIELDS if not e.get(f)]
        report.check(not missing, f"eval {eid}: record {', '.join(missing)} so runs are reproducible", warn=True)
        for item in e.get("rubric") or []:
            weight = item.get("weight") if isinstance(item, dict) else None
            if weight is not None:
                report.check(weight > 0, f"eval {eid}: rubric weight must be positive", warn=True)


def check_feature(feature_dir: Path) -> Report:
    report = Report()
    check_traceability(feature_dir, report)
    check_execution(feature_dir, report)
    check_agentic(feature_dir, report)
    check_agentic_execution(feature_dir, report)
    return report
