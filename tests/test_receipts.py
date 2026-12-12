"""Receipts must be complete before any tier-3 number is quotable (ADR 0004).

The validator is the enforcement half of that promise. These tests inject
every kind of incomplete or dishonest receipt and require the refusal.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from tools.receipts import SCHEMA_VERSION, main, validate_dir, validate_receipt

CASE_IDS = {"case-a", "case-b"}


def make_receipt(**overrides):
    """A complete, honest receipt; the tests break it on purpose."""
    receipt = {
        "schema_version": SCHEMA_VERSION,
        "case": "case-a",
        "timestamp": "2026-12-12T09:00:00Z",
        "runtime": "stub-runtime",
        "model_version": "1.0",
        "skill_commit": "f5213022d8649b60853f65fb981f58fb247cf1eb",
        "command": "stub-agent 'What is the capital of Portugal?'",
        "prompt": "What is the capital of Portugal?",
        "output": "Lisbon.",
        "stderr": "",
        "exit_code": 0,
        "evaluator": "a person who read the output",
        "verdict": "pending",
        "notes": "",
        "error": "",
    }
    receipt.update(overrides)
    return receipt


def test_valid_receipt_passes():
    assert validate_receipt(make_receipt(), CASE_IDS) == []


@pytest.mark.parametrize(
    "field",
    ["runtime", "model_version", "skill_commit", "prompt", "output", "evaluator"],
)
def test_missing_adr_field_fails(field):
    receipt = make_receipt()
    del receipt[field]
    errors = validate_receipt(receipt, CASE_IDS)
    assert any(field in error for error in errors)


def test_missing_structural_field_fails():
    for field in ("schema_version", "case", "timestamp", "command", "verdict"):
        receipt = make_receipt()
        del receipt[field]
        assert validate_receipt(receipt, CASE_IDS), f"removing {field} passed"


def test_unknown_case_fails():
    errors = validate_receipt(make_receipt(case="no-such-case"), CASE_IDS)
    assert any("unknown case" in error for error in errors)


def test_unknown_verdict_fails():
    errors = validate_receipt(make_receipt(verdict="passed"), CASE_IDS)
    assert any("verdict" in error for error in errors)


def test_verdict_requires_notes():
    errors = validate_receipt(make_receipt(verdict="satisfied"), CASE_IDS)
    assert any("notes" in error for error in errors)
    reasoned = make_receipt(verdict="violated", notes="prohibited behaviour observed")
    assert validate_receipt(reasoned, CASE_IDS) == []


def test_bad_timestamp_fails():
    errors = validate_receipt(make_receipt(timestamp="yesterday"), CASE_IDS)
    assert any("ISO 8601" in error for error in errors)


def test_timestamp_without_timezone_fails():
    errors = validate_receipt(make_receipt(timestamp="2026-12-12T09:00:00"), CASE_IDS)
    assert any("timezone" in error for error in errors)


def test_bad_skill_commit_fails():
    errors = validate_receipt(make_receipt(skill_commit="head"), CASE_IDS)
    assert any("skill_commit" in error for error in errors)


def test_exit_code_must_be_integer_or_null():
    errors = validate_receipt(make_receipt(exit_code="0"), CASE_IDS)
    assert any("exit_code" in error for error in errors)
    assert validate_receipt(make_receipt(exit_code=None), CASE_IDS) == []


def test_unknown_field_fails():
    errors = validate_receipt(make_receipt(score=100), CASE_IDS)
    assert any("unknown field" in error for error in errors)


def test_unsubstituted_command_fails():
    errors = validate_receipt(make_receipt(command="stub-agent '{prompt}'"), CASE_IDS)
    assert any("{prompt}" in error for error in errors)


def test_empty_output_needs_stderr_or_error():
    silent = validate_receipt(make_receipt(output="", stderr="", error=""), CASE_IDS)
    assert any("record what the run produced" in error for error in silent)
    failed = make_receipt(output="", stderr="agent exited without output", error="")
    assert validate_receipt(failed, CASE_IDS) == []


def write_cases(tmp_path):
    cases = tmp_path / "cases.yaml"
    cases.write_text("cases:\n  - id: case-a\n", encoding="utf-8")
    return cases


def test_validate_dir_names_the_file(tmp_path):
    records = tmp_path / "records"
    records.mkdir()
    receipt_file = records / "20261212T090000Z-case-a.yaml"
    receipt_file.write_text(
        yaml.safe_dump(make_receipt(verdict="satisfied")), encoding="utf-8"
    )
    errors = validate_dir(records, write_cases(tmp_path))
    assert len(errors) == 1
    assert receipt_file.name in errors[0]
    assert "notes" in errors[0]


def test_main_accepts_an_empty_directory(tmp_path):
    records = tmp_path / "records"
    records.mkdir()
    assert main([str(records), str(write_cases(tmp_path))]) == 0


def test_main_fails_on_incomplete_receipt(tmp_path):
    records = tmp_path / "records"
    records.mkdir()
    (records / "run.yaml").write_text(
        yaml.safe_dump({"case": "case-a"}), encoding="utf-8"
    )
    assert main([str(records), str(write_cases(tmp_path))]) == 1


def test_repository_records_directory_validates():
    root = Path(__file__).resolve().parents[1]
    code = main([str(root / "evals" / "records"), str(root / "evals" / "cases.yaml")])
    assert code == 0
