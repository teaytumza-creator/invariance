"""Drive the behavioural cases through a host runtime and record the receipt.

This is the recording half of tier 3, not the judging half. It runs each
selected case's prompt through a host command, captures the output, and writes
one receipt per case with every field ADR 0004 requires. It computes no score
and claims no verdict: every receipt starts ``verdict: pending``, and only an
evaluator who records the reasoning may change it.

The runner refuses to start without a runtime, a model version, an evaluator,
and a skill commit. A run that could not produce a complete receipt would
manufacture exactly the evidence this repository refuses to quote.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from tools.receipts import PROMPT_PLACEHOLDER, SCHEMA_VERSION
from tools.yaml_util import load_file

REPO_ROOT = Path(__file__).resolve().parents[1]


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="tools.run_cases",
        description="Run tier-3 cases through a host runtime and record receipts.",
    )
    parser.add_argument("--command", help="host command template; must contain {prompt}")
    parser.add_argument("--runtime", default="", help="the runtime that was loaded")
    parser.add_argument("--model-version", default="", help="the model that answered")
    parser.add_argument("--evaluator", default="", help="who attests and judges this run")
    parser.add_argument("--cases", type=Path, default=Path("evals/cases.yaml"))
    parser.add_argument("--records-dir", type=Path, default=Path("evals/records"))
    parser.add_argument("--filter", action="append", default=[], metavar="CASE_ID")
    parser.add_argument("--critical", action="store_true", help="run only critical cases")
    parser.add_argument(
        "--skill-commit",
        help="commit whose skills/ the runtime loaded (defaults to this repository's HEAD)",
    )
    parser.add_argument("--timeout", type=int, default=120, help="seconds per case")
    return parser.parse_args(argv)


def resolve_skill_commit(root: Path, override: str | None) -> str | None:
    """The commit whose skills/ the runtime loaded, if it can be attested."""
    if override:
        return override
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


def select_cases(cases: list[dict], wanted: list[str], critical_only: bool) -> list[dict]:
    """Pick the requested cases, refusing ids that do not exist."""
    by_id = {str(case["id"]): case for case in cases}
    unknown = [case_id for case_id in wanted if case_id not in by_id]
    if unknown:
        raise ValueError(f"unknown case id(s): {', '.join(unknown)}")
    selected = [by_id[case_id] for case_id in wanted] if wanted else list(cases)
    if critical_only:
        selected = [case for case in selected if case.get("critical")]
    return selected


def run_one(command: str, timeout: int) -> tuple[str, str, int | None, str]:
    """Run the host command once; a timeout is recorded, never hidden."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return "", "", None, f"timed out after {timeout}s"
    return result.stdout, result.stderr, result.returncode, ""


def receipt_path(records_dir: Path, case_id: str, stamp: str) -> Path:
    """One receipt path per run; a same-second rerun gets a serial suffix."""
    path = records_dir / f"{stamp}-{case_id}.yaml"
    serial = 2
    while path.exists():
        path = records_dir / f"{stamp}-{case_id}-{serial}.yaml"
        serial += 1
    return path


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)

    refusals: list[str] = []
    if not args.command:
        refusals.append("command must be provided")
    elif PROMPT_PLACEHOLDER not in args.command:
        refusals.append(f"command must contain {PROMPT_PLACEHOLDER}")
    for flag, value in (
        ("--runtime", args.runtime),
        ("--model-version", args.model_version),
        ("--evaluator", args.evaluator),
    ):
        if not value.strip():
            refusals.append(f"{flag} must not be empty")
    if args.timeout <= 0:
        refusals.append("--timeout must be positive")
    skill_commit = resolve_skill_commit(REPO_ROOT, args.skill_commit)
    if not skill_commit:
        refusals.append(
            "cannot attest the skill commit (not a git repository?); pass --skill-commit"
        )
    if refusals:
        for refusal in refusals:
            print(f"ERROR {refusal}")
        return 2

    try:
        data = load_file(args.cases)
    except OSError:
        print(f"ERROR cannot read cases file {args.cases}")
        return 2
    cases = data.get("cases", []) if isinstance(data, dict) else []
    try:
        selected = select_cases(cases, args.filter, args.critical)
    except ValueError as error:
        print(f"ERROR {error}")
        return 2
    if not selected:
        print("ERROR the given filters selected no cases")
        return 2

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for case in selected:
        case_id = str(case["id"])
        prompt = str(case["prompt"])
        command = args.command.replace(PROMPT_PLACEHOLDER, prompt)
        stdout, stderr, exit_code, error = run_one(command, args.timeout)
        receipt = {
            "schema_version": SCHEMA_VERSION,
            "case": case_id,
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "runtime": args.runtime,
            "model_version": args.model_version,
            "skill_commit": skill_commit,
            "command": command,
            "prompt": prompt,
            "output": stdout,
            "stderr": stderr,
            "exit_code": exit_code,
            "evaluator": args.evaluator,
            "verdict": "pending",
            "notes": "",
            "error": error,
        }
        path = receipt_path(args.records_dir, case_id, stamp)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            yaml.safe_dump(receipt, sort_keys=False, allow_unicode=True, width=100),
            encoding="utf-8",
        )
        state = f"error: {error}" if error else f"exit_code: {exit_code}"
        print(f"recorded {path} (verdict: pending, {state})")
    print(
        f"recorded {len(selected)} run(s). No verdict was computed: judge each "
        "output against the case's expected_behavior and prohibited_behavior, "
        "then record the verdict and the reasoning in the receipt."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
