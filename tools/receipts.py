"""Tier-3 run receipts: the format ADR 0004 demands, made checkable.

ADR 0004 ships the behavioural cases as specifications and refuses to quote a
number until a run records its runtime, model version, skill commit, input,
output, and evaluator. That requirement lived in prose. This module makes it
structural: a receipt missing any required field does not validate, and CI
runs the check, so an incomplete receipt cannot merge.

Validation is tier-1 work. It checks that a receipt is complete, not that the
judgement recorded in it is correct. Nothing here grades a response.
"""

from __future__ import annotations

import re
import sys
from datetime import datetime
from pathlib import Path

from tools.yaml_util import load_file

SCHEMA_VERSION = "1.0"
VERDICTS = ("pending", "satisfied", "violated")
PROMPT_PLACEHOLDER = "{prompt}"
# The six fields ADR 0004 requires before a tier-3 number is quotable.
ADR_FIELDS = (
    "runtime",
    "model_version",
    "skill_commit",
    "prompt",
    "output",
    "evaluator",
)
REQUIRED_FIELDS = (
    "schema_version",
    "case",
    "timestamp",
    "command",
    *ADR_FIELDS,
    "verdict",
)
OPTIONAL_FIELDS = ("stderr", "exit_code", "notes", "error")
KNOWN_FIELDS = (*REQUIRED_FIELDS, *OPTIONAL_FIELDS)
HEX_COMMIT = re.compile(r"[0-9a-f]{7,40}")


def load_case_ids(cases_path: Path) -> set[str]:
    """Read the case ids a receipt may legitimately reference."""
    data = load_file(cases_path)
    cases = data.get("cases", []) if isinstance(data, dict) else []
    return {
        str(case["id"])
        for case in cases
        if isinstance(case, dict) and "id" in case
    }


def _check_timestamp(value: str, errors: list[str]) -> None:
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        errors.append(f"timestamp is not ISO 8601: {value!r}")
        return
    if parsed.tzinfo is None:
        errors.append("timestamp must carry a timezone (use UTC)")


def validate_receipt(data: object, case_ids: set[str]) -> list[str]:
    """Return every problem with one receipt; an empty list means it validates."""
    if not isinstance(data, dict):
        return ["receipt is not a mapping"]
    errors: list[str] = []

    unknown = sorted(set(data) - set(KNOWN_FIELDS))
    if unknown:
        errors.append(f"unknown field(s): {', '.join(unknown)}")
    missing = [name for name in REQUIRED_FIELDS if name not in data]
    if missing:
        errors.append(f"missing field(s): {', '.join(missing)}")
    if errors:
        return errors

    if data["schema_version"] != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}")
    if data["case"] not in case_ids:
        errors.append(f"unknown case: {data['case']!r}")
    for name in ("runtime", "model_version", "skill_commit", "prompt", "evaluator", "command"):
        if not str(data[name]).strip():
            errors.append(f"{name} must not be empty")
    _check_timestamp(str(data["timestamp"]), errors)
    if not HEX_COMMIT.fullmatch(str(data["skill_commit"]).strip()):
        errors.append("skill_commit must be a git commit hash (7-40 hex characters)")
    if PROMPT_PLACEHOLDER in str(data["command"]):
        errors.append(
            "command still contains {prompt}: the run never received the case prompt"
        )
    if data["verdict"] not in VERDICTS:
        errors.append(f"verdict must be one of: {', '.join(VERDICTS)}")
    elif data["verdict"] != "pending" and not str(data.get("notes", "")).strip():
        errors.append("a recorded verdict requires notes: what was observed")
    if (
        not str(data["output"]).strip()
        and not str(data.get("stderr", "")).strip()
        and not str(data.get("error", "")).strip()
    ):
        errors.append("output, stderr, and error are all empty: record what the run produced")
    for name in ("stderr", "notes", "error"):
        if name in data and not isinstance(data[name], str):
            errors.append(f"{name} must be a string")
    if "exit_code" in data:
        code = data["exit_code"]
        if code is not None and (isinstance(code, bool) or not isinstance(code, int)):
            errors.append("exit_code must be an integer or null")
    return errors


def validate_dir(records_dir: Path, cases_path: Path) -> list[str]:
    """Validate every receipt file; an absent or empty directory is clean."""
    case_ids = load_case_ids(cases_path)
    errors: list[str] = []
    for path in sorted(records_dir.glob("*.yaml")):
        try:
            data = load_file(path)
        except Exception as problem:  # a receipt that does not parse is a reportable defect
            errors.append(f"{path.name}: does not parse ({problem})")
            continue
        errors.extend(f"{path.name}: {problem}" for problem in validate_receipt(data, case_ids))
    return errors


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    records_dir = Path(argv[0]) if argv else Path("evals/records")
    cases_path = Path(argv[1]) if len(argv) > 1 else Path("evals/cases.yaml")
    if not records_dir.is_dir():
        print(f"OK    {records_dir} does not exist; no run has been claimed")
        return 0
    try:
        errors = validate_dir(records_dir, cases_path)
    except OSError:
        print(f"ERROR cannot read {cases_path}")
        return 1
    if errors:
        for error in errors:
            print(f"ERROR {error}")
        return 1
    count = len(list(records_dir.glob("*.yaml")))
    print(f"OK    {count} receipt(s) complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
