"""Routing measurement, including its declared limits.

The limit tests matter as much as the accuracy tests: the tool must refuse to
report a number it cannot support.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.routing import (
    Prompt,
    Skill,
    decide,
    load_prompts,
    rank,
    read_routing_text,
    render,
    score,
    tokens,
)

SKILL_MD = """---
name: demo
description: Diagnose intermittent failures and compare constrained options.
---
# Body
This body text mentions translation and formatting and sorting, which must not
influence routing because a runtime never sees it at selection time.
"""


def make_skill(root: Path, name: str, description: str) -> Path:
    skill = root / name
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: {description}\n---\n# Body\n",
        encoding="utf-8",
    )
    return skill


def test_tokens_stem_and_drop_stopwords():
    assert tokens("The diagnoses and failures") == ["diagnos", "failur"]


def test_routing_text_uses_only_name_and_description(tmp_path):
    skill = make_skill(
        tmp_path, "demo", "Diagnose intermittent failures and compare options"
    )
    text = read_routing_text(skill / "SKILL.md")
    assert "diagnose" in text.lower()
    assert "translation" not in text.lower()


def test_exclusion_clause_is_stripped(tmp_path):
    """Bag-of-words cannot represent negation, so it must not see the tokens."""
    skill = make_skill(
        tmp_path, "demo", "Diagnose intermittent failures. Not for translation."
    )
    text = read_routing_text(skill / "SKILL.md")
    assert "translation" not in text.lower()


def test_exclusion_stripping_can_be_disabled(tmp_path):
    skill = make_skill(tmp_path, "demo", "Diagnose failures. Not for translation.")
    text = read_routing_text(skill / "SKILL.md", strip_exclusions=False)
    assert "translation" in text.lower()


def test_decide_returns_none_below_threshold():
    assert decide({"demo": 0.01}, threshold=0.5) == "none"


def test_decide_returns_best_above_threshold():
    assert decide({"a": 0.9, "b": 0.2}, threshold=0.5) == "a"


def test_decide_on_empty_scores_returns_none():
    assert decide({}, threshold=0.5) == "none"


def test_rank_counts_only_positive_prompts():
    skills = [Skill("demo", "diagnose failures")]
    prompts = [
        Prompt("p1", "diagnose this failure", "demo", "positive"),
        Prompt("p2", "translate this", "none", "negative"),
    ]
    result = rank(score(skills, prompts), skills)
    assert result.positives == 1
    assert result.rank1 == 1
    assert result.recall_at_1 == 1.0


def test_render_refuses_precision_with_one_skill():
    """The core honesty requirement: no number the method cannot support."""
    skills = [Skill("demo", "diagnose failures")]
    prompts = [Prompt("p1", "diagnose this", "demo", "positive")]
    rows = score(skills, prompts)
    report = render(rows, rank(rows, skills), skills, 0.9)
    assert "not measurable" in report
    assert "Correct skill ranked first" in report
    assert "precision number is claimed" in report


def test_render_includes_precision_with_two_skills():
    skills = [Skill("alpha", "diagnose failures"), Skill("beta", "format text")]
    prompts = [Prompt("p1", "diagnose this failure", "alpha", "positive")]
    rows = score(skills, prompts)
    report = render(rows, rank(rows, skills), skills, 0.9)
    assert "not measurable" not in report


def test_render_always_states_the_negation_limit():
    skills = [Skill("demo", "diagnose failures")]
    prompts = [Prompt("p1", "diagnose this", "demo", "positive")]
    rows = score(skills, prompts)
    report = render(rows, rank(rows, skills), skills, 0.9)
    assert "Negation is invisible" in report


def test_load_prompts_validates_fields(tmp_path):
    path = tmp_path / "routing.yaml"
    path.write_text("prompts:\n  - id: a\n    text: b\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing string field"):
        load_prompts(path)


def test_load_prompts_rejects_non_mapping_entry(tmp_path):
    path = tmp_path / "routing.yaml"
    path.write_text("prompts:\n  - just-a-string\n", encoding="utf-8")
    with pytest.raises(ValueError, match="must be a mapping"):
        load_prompts(path)


def test_transitive_verb_trap_is_not_a_trigger(tmp_path):
    """'turn X into Y' shares the token 'turn' with the description.

    This is the false positive that the earlier implementation produced and
    that motivated the stopword list.
    """
    skill = make_skill(
        tmp_path, "demo", "Turn an uncertain request into a checkable result."
    )
    skills = [Skill("demo", read_routing_text(skill / "SKILL.md"))]
    prompt = [Prompt("c", "Turn this JSON into YAML.", "none", "negative")]
    scores = score(skills, prompt)[0][1]
    assert scores["demo"] < 0.05


def test_repository_prompts_file_is_valid():
    root = Path(__file__).resolve().parents[1]
    prompts = load_prompts(root / "evals" / "routing.yaml")
    assert len(prompts) >= 20
    assert {p.expected for p in prompts} <= {"invariance", "synthesis", "none"}
    assert sum(1 for p in prompts if p.should_trigger) >= 10
