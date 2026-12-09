"""The traceability gate: rules without cases must fail the build."""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.traceability import (
    Conflict,
    build_report,
    extract_rules,
    gather_rules,
    load_cases,
    main,
    render_markdown,
)


def test_extracts_rule_ids_in_order():
    body = """
<!-- rule: R-ONE-01 -->
First rule text.

<!-- rule: R-TWO-02 -->
Second rule text.
"""
    rules = extract_rules(body)
    assert [rule.id for rule in rules] == ["R-ONE-01", "R-TWO-02"]


def test_captures_following_text():
    rules = extract_rules("<!-- rule: R-A-01 -->\nDo the thing.\n")
    assert rules[0].text == "Do the thing."


def test_captures_line_number():
    rules = extract_rules("line one\n\n<!-- rule: R-A-01 -->\nText.\n")
    assert rules[0].line == 3


def test_duplicate_rule_id_is_rejected():
    body = "<!-- rule: R-A-01 -->\nX\n<!-- rule: R-A-01 -->\nY\n"
    with pytest.raises(ValueError, match="duplicate rule id"):
        extract_rules(body)


def test_no_rules_returns_empty_list():
    assert extract_rules("just prose, no markers") == []


def test_case_covers_rule():
    rules = extract_rules("<!-- rule: R-A-01 -->\nText.\n")
    rules, conflicts = build_report(rules, [{"id": "case-1", "rules": ["R-A-01"]}])
    assert rules[0].cases == ["case-1"]
    assert conflicts == []


def test_case_appears_once_even_if_listed_twice():
    rules = extract_rules("<!-- rule: R-A-01 -->\nText.\n")
    rules, _ = build_report(
        rules, [{"id": "case-1", "rules": ["R-A-01", "R-A-01"]}]
    )
    assert rules[0].cases == ["case-1"]


def test_case_referencing_unknown_rule_is_a_conflict():
    rules = extract_rules("<!-- rule: R-A-01 -->\nText.\n")
    _, conflicts = build_report(rules, [{"id": "case-1", "rules": ["R-MISSING-99"]}])
    assert conflicts == [Conflict(case="case-1", rule="R-MISSING-99")]


def test_uncovered_rule_is_detected():
    rules = extract_rules("<!-- rule: R-A-01 -->\nText.\n<!-- rule: R-B-02 -->\nOther.\n")
    rules, _ = build_report(rules, [{"id": "case-1", "rules": ["R-A-01"]}])
    assert rules[1].covered is False


def test_render_includes_coverage_percentage():
    rules = extract_rules("<!-- rule: R-A-01 -->\nA.\n<!-- rule: R-B-02 -->\nB.\n")
    rules, conflicts = build_report(rules, [{"id": "case-1", "rules": ["R-A-01"]}])
    report = render_markdown(rules, conflicts, [{"id": "case-1"}])
    assert "1 (50%)" in report
    assert "**uncovered**" in report


def test_render_escapes_pipes():
    rules = extract_rules("<!-- rule: R-A-01 -->\na | b\n")
    rules, conflicts = build_report(rules, [{"id": "c", "rules": ["R-A-01"]}])
    assert "a \\| b" in render_markdown(rules, conflicts, [])


def test_load_cases_accepts_mapping_wrapper(tmp_path):
    path = tmp_path / "cases.yaml"
    path.write_text("cases:\n  - id: a\n  - id: b\n", encoding="utf-8")
    assert len(load_cases(path)) == 2


def test_load_cases_accepts_bare_list(tmp_path):
    path = tmp_path / "cases.yaml"
    path.write_text("- id: a\n", encoding="utf-8")
    assert len(load_cases(path)) == 1


def test_load_cases_rejects_non_list(tmp_path):
    path = tmp_path / "cases.yaml"
    path.write_text("cases: not-a-list\n", encoding="utf-8")
    with pytest.raises(ValueError, match="must be a list"):
        load_cases(path)


def test_main_fails_when_a_rule_is_uncovered(tmp_path):
    skill = tmp_path / "skills" / "demo"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: demo\ndescription: x\n---\n"
        "<!-- rule: R-A-01 -->\nA\n<!-- rule: R-B-02 -->\nB\n",
        encoding="utf-8",
    )
    cases = tmp_path / "cases.yaml"
    cases.write_text("cases:\n  - id: c1\n    rules: [R-A-01]\n", encoding="utf-8")
    assert main([str(skill), str(cases)]) == 1


def test_main_passes_when_all_rules_covered(tmp_path):
    skill = tmp_path / "skills" / "demo"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: demo\ndescription: x\n---\n<!-- rule: R-A-01 -->\nA\n",
        encoding="utf-8",
    )
    cases = tmp_path / "cases.yaml"
    cases.write_text("cases:\n  - id: c1\n    rules: [R-A-01]\n", encoding="utf-8")
    assert main([str(skill), str(cases)]) == 0


def test_main_writes_report_file(tmp_path):
    skill = tmp_path / "skills" / "demo"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: demo\ndescription: x\n---\n<!-- rule: R-A-01 -->\nA\n",
        encoding="utf-8",
    )
    cases = tmp_path / "cases.yaml"
    cases.write_text("cases:\n  - id: c1\n    rules: [R-A-01]\n", encoding="utf-8")
    out = tmp_path / "reports" / "coverage.md"
    main([str(skill), str(cases), str(out)])
    assert out.is_file()
    assert "R-A-01" in out.read_text(encoding="utf-8")


def test_gather_rules_collects_multiple_skills(tmp_path):
    for name, rule_id in (("alpha", "R-A-01"), ("beta", "R-B-02")):
        skill = tmp_path / name
        skill.mkdir()
        (skill / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: x\n---\n<!-- rule: {rule_id} -->\nText.\n",
            encoding="utf-8",
        )
    rules = gather_rules(tmp_path)
    assert [(rule.skill, rule.id) for rule in rules] == [
        ("alpha", "R-A-01"),
        ("beta", "R-B-02"),
    ]


def test_cross_skill_duplicate_rule_id_is_rejected(tmp_path):
    for name in ("alpha", "beta"):
        skill = tmp_path / name
        skill.mkdir()
        (skill / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: x\n---\n<!-- rule: R-A-01 -->\nText.\n",
            encoding="utf-8",
        )
    with pytest.raises(ValueError, match="duplicate rule id"):
        gather_rules(tmp_path)


def test_repository_rules_are_all_covered():
    """Guard against editing any SKILL.md without extending the cases."""
    root = Path(__file__).resolve().parents[1]
    rules = gather_rules(root / "skills")
    cases = load_cases(root / "evals" / "cases.yaml")
    rules, conflicts = build_report(rules, cases)
    assert conflicts == []
    assert all(rule.covered for rule in rules), [
        rule.id for rule in rules if not rule.covered
    ]
