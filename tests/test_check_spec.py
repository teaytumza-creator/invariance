"""Specification checks, with a fixture builder so each rule is isolated."""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.check_spec import check_tree, split_frontmatter

VALID = """---
name: demo-skill
description: A skill used only to exercise the validator.
---

# Demo

Body text.
"""


def make_skill(root: Path, text: str = VALID, name: str = "demo-skill") -> Path:
    skill = root / name
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(text, encoding="utf-8")
    return skill


def errors_for(tmp_path: Path, text: str, name: str = "demo-skill") -> list[str]:
    make_skill(tmp_path, text, name)
    reports = check_tree(tmp_path)
    return [error for report in reports for error in report.errors]


def test_valid_skill_passes(tmp_path):
    assert errors_for(tmp_path, VALID) == []


def test_missing_frontmatter_is_an_error(tmp_path):
    errors = errors_for(tmp_path, "# No frontmatter here\n")
    assert any("frontmatter" in error for error in errors)


def test_unclosed_frontmatter_is_an_error(tmp_path):
    errors = errors_for(tmp_path, "---\nname: demo-skill\ndescription: x\n")
    assert any("frontmatter" in error for error in errors)


def test_name_must_match_directory(tmp_path):
    text = VALID.replace("name: demo-skill", "name: other-skill")
    assert any("must match the directory" in error for error in errors_for(tmp_path, text))


def test_name_must_be_lowercase(tmp_path):
    text = VALID.replace("name: demo-skill", "name: Demo-Skill")
    errors = errors_for(tmp_path, text, name="Demo-Skill")
    assert any("lowercase" in error for error in errors)


def test_name_must_not_have_consecutive_hyphens(tmp_path):
    text = VALID.replace("name: demo-skill", "name: demo--skill")
    errors = errors_for(tmp_path, text, name="demo--skill")
    assert any("hyphen" in error for error in errors)


def test_name_length_limit(tmp_path):
    long_name = "a" * 65
    text = VALID.replace("name: demo-skill", f"name: {long_name}")
    errors = errors_for(tmp_path, text, name=long_name)
    assert any("limit is 64" in error for error in errors)


def test_description_is_required(tmp_path):
    text = """---
name: demo-skill
metadata:
  version: "1.0"
---
"""
    assert any("description" in error for error in errors_for(tmp_path, text))


def test_description_length_limit(tmp_path):
    text = VALID.replace(
        "description: A skill used only to exercise the validator.",
        "description: " + "x" * 1025,
    )
    assert any("limit is 1024" in error for error in errors_for(tmp_path, text))


def test_unknown_frontmatter_key_is_an_error(tmp_path):
    text = VALID.replace("name: demo-skill", "name: demo-skill\ncustom_field: 1")
    assert any("non-spec key" in error for error in errors_for(tmp_path, text))


def test_license_is_allowed(tmp_path):
    text = VALID.replace("name: demo-skill", "name: demo-skill\nlicense: MIT")
    assert errors_for(tmp_path, text) == []


def test_compatibility_length_limit(tmp_path):
    text = VALID.replace("name: demo-skill", "name: demo-skill\ncompatibility: " + "x" * 501)
    assert any("compatibility" in error for error in errors_for(tmp_path, text))


def test_compatibility_within_limit_is_fine(tmp_path):
    text = VALID.replace("name: demo-skill", "name: demo-skill\ncompatibility: " + "x" * 500)
    assert errors_for(tmp_path, text) == []


def test_metadata_must_be_a_mapping(tmp_path):
    text = VALID.replace("name: demo-skill", "name: demo-skill\nmetadata: not-a-mapping")
    assert any("metadata" in error for error in errors_for(tmp_path, text))


def test_byte_order_mark_does_not_break_parsing(tmp_path):
    """Editors add a BOM silently; it must not hide the frontmatter."""
    errors = errors_for(tmp_path, "\ufeff" + VALID)
    assert errors == []


def test_duplicate_frontmatter_key_is_an_error(tmp_path):
    text = VALID.replace("name: demo-skill", "name: demo-skill\nname: again")
    assert any("duplicate" in error for error in errors_for(tmp_path, text))


def test_missing_skill_directory_is_an_error(tmp_path):
    skill = tmp_path / "empty-skill"
    skill.mkdir()
    errors = [error for report in check_tree(tmp_path) for error in report.errors]
    assert any("missing SKILL.md" in error for error in errors)


def test_no_skills_at_all_is_an_error(tmp_path):
    errors = [error for report in check_tree(tmp_path) for error in report.errors]
    assert errors


def test_long_body_produces_a_warning_not_an_error(tmp_path):
    long_body = VALID + "\n" + "\n".join(f"line {i}" for i in range(600))
    make_skill(tmp_path, long_body)
    report = check_tree(tmp_path)[0]
    assert report.ok
    assert any("recommends" in warning for warning in report.warnings)


def test_split_frontmatter_returns_body():
    raw, body = split_frontmatter(VALID)
    assert raw is not None
    assert "description" in raw
    assert body.lstrip().startswith("# Demo")


def test_invalid_yaml_in_frontmatter_is_an_error(tmp_path):
    text = "---\nname: demo-skill\ndescription: [unclosed\n---\n"
    assert any("YAML" in error for error in errors_for(tmp_path, text))


@pytest.mark.parametrize("name", ["a", "a1", "a-b", "a-b-c", "1-2-3"])
def test_valid_names_are_accepted(tmp_path, name):
    text = VALID.replace("name: demo-skill", f"name: {name}")
    assert errors_for(tmp_path, text, name=name) == []
