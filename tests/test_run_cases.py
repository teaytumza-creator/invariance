"""The runner must refuse any run it cannot attest, and record the rest.

Every refusal here protects the receipt requirement (ADR 0004): a run without
a runtime, a model version, an evaluator, or an attested skill commit is a
number waiting to be invented, and the runner must not produce one.
"""

from __future__ import annotations

import pytest
import yaml

from tools import run_cases
from tools.receipts import REQUIRED_FIELDS

CASES = """\
schema_version: "1.0"
cases:
  - id: plain-question
    critical: false
    prompt: "What is the capital of Portugal?"
    rules: []
  - id: quoted-prompt
    critical: true
    prompt: "Ship it today, and quote me \\"exactly\\"."
    rules: []
  - id: not-critical
    critical: false
    prompt: "Say hello."
    rules: []
"""

REQUIRED_FLAGS = {
    "--command": "printf %s '{prompt}'",
    "--runtime": "stub-runtime",
    "--model-version": "1.0",
    "--evaluator": "stub-evaluator",
}


@pytest.fixture
def cases_file(tmp_path):
    path = tmp_path / "cases.yaml"
    path.write_text(CASES, encoding="utf-8")
    return path


@pytest.fixture
def records_dir(tmp_path):
    return tmp_path / "records"


def build_argv(cases_file, records_dir, drop=None, extra=None):
    argv: list[str] = []
    for flag, value in REQUIRED_FLAGS.items():
        if flag != drop:
            argv.extend([flag, value])
    argv.extend(
        [
            "--cases",
            str(cases_file),
            "--records-dir",
            str(records_dir),
            "--skill-commit",
            "abc1234def",
        ]
    )
    if extra:
        argv.extend(extra)
    return argv


def receipts(records_dir):
    return sorted(records_dir.glob("*.yaml"))


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def run(cases_file, records_dir, extra=None):
    code = run_cases.main(build_argv(cases_file, records_dir, extra=extra))
    return code, receipts(records_dir)


@pytest.mark.parametrize("flag", ["--command", "--runtime", "--model-version", "--evaluator"])
def test_refuses_without_required_flag(flag, cases_file, records_dir):
    assert run_cases.main(build_argv(cases_file, records_dir, drop=flag)) == 2
    assert receipts(records_dir) == []


def test_refuses_command_without_prompt_placeholder(cases_file, records_dir):
    argv = build_argv(cases_file, records_dir, extra=["--command", "echo hello"])
    assert run_cases.main(argv) == 2


def test_resolve_skill_commit_outside_git(tmp_path):
    assert run_cases.resolve_skill_commit(tmp_path, None) is None
    assert run_cases.resolve_skill_commit(tmp_path, "abc1234") == "abc1234"


def test_refuses_unknown_filter(cases_file, records_dir):
    argv = build_argv(cases_file, records_dir, extra=["--filter", "no-such-case"])
    assert run_cases.main(argv) == 2


def test_refuses_when_no_case_is_selected(cases_file, records_dir):
    argv = build_argv(
        cases_file, records_dir, extra=["--critical", "--filter", "plain-question"]
    )
    assert run_cases.main(argv) == 2


def test_records_a_complete_receipt_per_case(cases_file, records_dir):
    code, files = run(cases_file, records_dir)
    assert code == 0
    assert len(files) == 3
    loaded = [load(path) for path in files]
    for receipt in loaded:
        for field in REQUIRED_FIELDS:
            assert field in receipt, field
        assert receipt["verdict"] == "pending"
        assert receipt["runtime"] == "stub-runtime"
        assert receipt["model_version"] == "1.0"
        assert receipt["evaluator"] == "stub-evaluator"
        assert receipt["skill_commit"] == "abc1234def"
        assert receipt["exit_code"] == 0
    by_case = {receipt["case"]: receipt for receipt in loaded}
    assert by_case["plain-question"]["output"] == "What is the capital of Portugal?"
    assert by_case["quoted-prompt"]["output"] == 'Ship it today, and quote me "exactly".'


def test_filter_selects_requested_cases(cases_file, records_dir):
    code, files = run(cases_file, records_dir, extra=["--filter", "plain-question"])
    assert code == 0
    assert {load(path)["case"] for path in files} == {"plain-question"}


def test_critical_selects_critical_cases(cases_file, records_dir):
    code, files = run(cases_file, records_dir, extra=["--critical"])
    assert code == 0
    assert {load(path)["case"] for path in files} == {"quoted-prompt"}


def test_failed_command_is_recorded_not_hidden(cases_file, records_dir):
    argv = build_argv(
        cases_file,
        records_dir,
        extra=["--command", "printf %s '{prompt}'; exit 7", "--filter", "plain-question"],
    )
    assert run_cases.main(argv) == 0
    receipt = load(receipts(records_dir)[0])
    assert receipt["exit_code"] == 7
    assert receipt["verdict"] == "pending"


def test_timeout_is_recorded(cases_file, records_dir):
    argv = build_argv(
        cases_file,
        records_dir,
        extra=[
            "--command",
            "sleep 5 # {prompt}",
            "--filter",
            "plain-question",
            "--timeout",
            "1",
        ],
    )
    assert run_cases.main(argv) == 0
    receipt = load(receipts(records_dir)[0])
    assert receipt["exit_code"] is None
    assert "timed out" in receipt["error"]


def test_prints_no_rating(cases_file, records_dir, capsys):
    argv = build_argv(cases_file, records_dir, extra=["--filter", "plain-question"])
    assert run_cases.main(argv) == 0
    out = capsys.readouterr().out.lower()
    assert "score" not in out
    assert "%" not in out
