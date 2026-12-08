"""Documentation claims must match the repository.

This file exists because the README once said "~150 lines" for a 255-line file
and "100+ tests" for a suite of 102 — during the very first audit. Drift between
what a repository says and what it contains is the same defect the skill
forbids: a claim asserted without checking.

If you change a number in the repository, change the README in the same commit
or this test fails.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from tools.routing import load_prompts
from tools.traceability import extract_rules, load_cases

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
SKILL = ROOT / "skills" / "invariance" / "SKILL.md"


def claimed(pattern: str) -> int:
    match = re.search(pattern, README)
    assert match, f"README no longer contains a claim matching {pattern!r}"
    return int(match.group(1))


def test_rule_count_claim():
    claimed_count = claimed(r"(\d+) numbered rules")
    actual = len(extract_rules(SKILL.read_text(encoding="utf-8")))
    assert claimed_count == actual, (
        f"README claims {claimed_count} rules, repository has {actual}"
    )


def test_case_count_claim():
    claimed_count = claimed(r"(\d+) behavioural cases")
    actual = len(load_cases(ROOT / "evals" / "cases.yaml"))
    assert claimed_count == actual, (
        f"README claims {claimed_count} cases, repository has {actual}"
    )


def test_routing_prompt_count_claim():
    claimed_count = claimed(r"# (\d+) routing prompts")
    actual = len(load_prompts(ROOT / "evals" / "routing.yaml"))
    assert claimed_count == actual, (
        f"README claims {claimed_count} routing prompts, repository has {actual}"
    )


def test_skill_line_count_claim():
    claimed_count = claimed(r"entry point, (\d+) lines")
    actual = SKILL.read_text(encoding="utf-8").count("\n")
    assert claimed_count == actual, (
        f"README claims {claimed_count} lines, SKILL.md has {actual}"
    )


def count_test_functions() -> int:
    """Count collected test functions by parsing the test modules.

    pytest cannot report its own final count from inside a test, so the count is
    derived statically: every ``def test_*`` at module level, plus one per
    parametrised case. This is what ``pytest --collect-only`` would report.
    """
    total = 0
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                params = 0
                for decorator in node.decorator_list:
                    if (
                        isinstance(decorator, ast.Call)
                        and getattr(decorator.func, "attr", "") == "parametrize"
                        and len(decorator.args) >= 2
                        and isinstance(decorator.args[1], ast.List | ast.Tuple)
                    ):
                        params = max(params, len(decorator.args[1].elts))
                total += params or 1
    return total


def test_test_count_claim():
    claimed_count = claimed(r"pytest -q\s+# (\d+) tests")
    match = re.search(r"# (\d+) tests, including this repo's own failures", README)
    assert match, "README no longer states a test count"
    assert int(match.group(1)) == claimed_count, "the two README counts disagree"
    actual = count_test_functions()
    assert claimed_count == actual, (
        f"README claims {claimed_count} tests, repository has {actual}"
    )


@pytest.mark.parametrize(
    "claim",
    [
        "Tier\n1 and 2 are proven here in CI on every pull request; tier 3 is not",
    ],
)
def test_negative_claims_are_still_present(claim):
    """The honesty statements must not be quietly deleted in a later edit."""
    assert claim in README


def test_readme_states_tier3_is_not_automated():
    assert "Tier 3 is not automated" in README


def test_readme_states_routing_is_lexical_only():
    assert "lexical only" in README or "Lexical only" in README


def test_skill_frontmatter_license_matches_license_file():
    frontmatter = SKILL.read_text(encoding="utf-8").split("---")[1]
    assert "license: MIT" in frontmatter
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert license_text.startswith("MIT License")
