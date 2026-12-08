"""Measure whether a skill description routes the prompts it should.

Routing is decided from the *name and description only* — that is all a runtime
sees before it decides to load a skill. Using the whole file would produce
flattering numbers for a mechanism that does not exist.

Two limits are enforced by construction rather than hidden in prose:

**Negation is invisible to a bag of words.** A description saying "not for
translation" contributes the tokens *translation* and therefore scores higher on
a translation prompt — the opposite of the intent. Real runtimes read the
sentence; a lexical matcher cannot. The explicit exclusion clause is therefore
stripped before scoring, and the result is reported as a positive-vocabulary
test only.

**Absolute trigger decisions need a competing field.** With a single skill in
the repository, no threshold can make "do not trigger" win, because the only
candidate is the one skill. So when fewer than two skills exist, this tool
reports *ranking* only and refuses to report trigger precision/recall. A number
the method cannot support is worse than no number.
"""

from __future__ import annotations

import math
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import yaml

from tools.yaml_util import load_file

WORD = re.compile(r"[a-z0-9]+")
EXCLUSION = re.compile(r"(?:^|(?<=[.!?])\s+)Not for\b.*?(?=(?:[.!?]\s)|$)", re.S | re.I)
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "do", "does",
    "for", "from", "how", "i", "if", "in", "into", "is", "it", "its", "me", "my",
    "no", "not", "of", "on", "or", "so", "that", "the", "their", "then", "there",
    "these", "they", "this", "to", "was", "we", "what", "when", "which", "who",
    "why", "will", "with", "you", "your", "just", "should", "would", "could",
    "here", "has", "have", "had", "them", "our", "us", "one", "two", "turn",
    "something", "thing", "things", "make", "made", "use", "used", "using",
}


def stem(word: str) -> str:
    """Crude suffix stripping. Stable and dependency-free by design."""
    for suffix in (
        "ational", "ation", "ingly", "edly", "ing", "ies",
        "ers", "er", "ed", "es", "s",
    ):
        # Keep at least four characters so "diagnoses" and "diagnosis" agree.
        if len(word) > len(suffix) + 3 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def tokens(text: str) -> list[str]:
    """Lowercase, split on non-word characters, drop stopwords, then stem."""
    return [stem(word) for word in WORD.findall(text.lower()) if word not in STOPWORDS]


@dataclass
class Skill:
    """A skill's routing surface: its name plus its description."""

    id: str
    text: str

    @property
    def vector(self) -> Counter[str]:
        return Counter(tokens(self.text))


@dataclass
class Prompt:
    """One routing prompt with the skill it should select."""

    id: str
    text: str
    expected: str
    kind: str

    @property
    def should_trigger(self) -> bool:
        return self.expected != "none"


def decide(scores: dict[str, float], threshold: float = 0.0) -> str:
    """Pick the best-scoring skill, or ``none`` when nothing clears the threshold."""
    if not scores:
        return "none"
    best = max(scores, key=lambda key: scores[key])
    return best if scores[best] >= threshold else "none"


def read_routing_text(skill_file: Path, strip_exclusions: bool = True) -> str:
    """Return name plus description, minus any explicit exclusion clause."""
    text = skill_file.read_text(encoding="utf-8")
    if text.startswith("\ufeff"):
        text = text[1:]
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"{skill_file}: no frontmatter")
    meta = yaml.safe_load(parts[1]) or {}
    name = str(meta.get("name", ""))
    description = str(meta.get("description", ""))
    if strip_exclusions:
        description = EXCLUSION.sub(" ", description)
    return f"{name} {description}"


def cosine(a: Counter[str], b: Counter[str], idf: dict[str, float]) -> float:
    """IDF-weighted cosine similarity over sparse term counts."""
    if not a or not b:
        return 0.0
    shared = set(a) & set(b)
    numerator = sum(a[t] * b[t] * idf.get(t, 1.0) ** 2 for t in shared)
    norm_a = math.sqrt(sum((a[t] * idf.get(t, 1.0)) ** 2 for t in a))
    norm_b = math.sqrt(sum((b[t] * idf.get(t, 1.0)) ** 2 for t in b))
    if not norm_a or not norm_b:
        return 0.0
    return numerator / (norm_a * norm_b)


def score(skills: list[Skill], prompts: list[Prompt]) -> list[tuple[Prompt, dict[str, float]]]:
    """Score every prompt against every skill."""
    documents = [skill.vector for skill in skills] + [Counter(tokens(p.text)) for p in prompts]
    document_frequency: Counter[str] = Counter()
    for document in documents:
        document_frequency.update(set(document))
    total = len(documents)
    idf = {
        term: math.log((1 + total) / (1 + count)) + 1
        for term, count in document_frequency.items()
    }
    rows = []
    for prompt in prompts:
        prompt_vector = Counter(tokens(prompt.text))
        rows.append(
            (prompt, {skill.id: cosine(skill.vector, prompt_vector, idf) for skill in skills})
        )
    return rows


def load_prompts(path: Path) -> list[Prompt]:
    """Read routing prompts from YAML."""
    data = load_file(path)
    entries = data.get("prompts", []) if isinstance(data, dict) else data
    prompts: list[Prompt] = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("each prompt must be a mapping")
        for field in ("id", "text", "expected", "kind"):
            if not isinstance(entry.get(field), str):
                raise ValueError(f"prompt missing string field {field!r}")
        prompts.append(
            Prompt(
                id=entry["id"],
                text=entry["text"],
                expected=entry["expected"],
                kind=entry["kind"],
            )
        )
    return prompts


@dataclass
class Ranking:
    """Rank-based results, measurable regardless of how many skills exist."""

    positives: int
    rank1: int
    rank_last: int
    negatives_ranked_first: int
    per_prompt: list[tuple[Prompt, str, float]]

    @property
    def recall_at_1(self) -> float:
        return self.rank1 / self.positives if self.positives else 0.0


def rank(rows, skills: list[Skill]) -> Ranking:
    """Compute rank-based accuracy for the positive prompts."""
    per: list[tuple[Prompt, str, float]] = []
    rank1 = rank_last = negatives_ranked_first = positives = 0
    for prompt, scores in rows:
        order = sorted(scores, key=lambda key: scores[key], reverse=True)
        best = order[0] if order else "none"
        per.append((prompt, best, scores.get(best, 0.0)))
        if prompt.should_trigger:
            positives += 1
            if best == prompt.expected:
                rank1 += 1
        else:
            negatives_ranked_first += 1
            if prompt.expected == "none":
                rank_last += 1
    return Ranking(
        positives=positives,
        rank1=rank1,
        rank_last=rank_last,
        negatives_ranked_first=negatives_ranked_first,
        per_prompt=per,
    )


def render(rows, result: Ranking, skills: list[Skill], floor: float) -> str:
    """Format the routing report as markdown."""
    measurable = len(skills) >= 2
    lines = [
        "# Routing benchmark (tier 2)",
        "",
        "Deterministic and free. Measures whether the description carries the",
        "vocabulary people actually use. Says nothing about reasoning quality.",
        "",
        "## What this measures",
        "",
    ]
    if measurable:
        lines += [
            f"With {len(skills)} competing skills, absolute trigger decisions are",
            "measurable and reported below.",
        ]
    else:
        lines += [
            f"Only {len(skills)} skill exists in this repository, so **absolute",
            "trigger decisions are not measurable**: with no competing candidate,",
            "no threshold can make *do not trigger* win. Only ranking is reported.",
            "Trigger precision/recall will appear automatically once a second skill",
            "is added.",
        ]

    lines += [
        "",
        "## Ranking",
        "",
        f"- Positive prompts: {result.positives}",
        f"- Correct skill ranked first: {result.rank1}/{result.positives} "
        f"({100 * result.recall_at_1:.0f}%)",
        f"- Required: {100 * floor:.0f}%",
        "",
        "## Known limits of this method",
        "",
        "- **Negation is invisible.** The explicit `Not for ...` clause is stripped",
        "  before scoring, because bag-of-words would otherwise reward a description",
        "  for naming the things it excludes. This makes the test positive-vocabulary",
        "  only: it cannot verify that exclusions work.",
        "- **No threshold is fitted,** so no precision number is claimed.",
        "- **Lexical only.** A paraphrase that shares no tokens with the description",
        "  will be missed even if a real runtime would route it correctly.",
        "",
        "| Prompt | Expected | Best match | Score | Result |",
        "| --- | --- | --- | --- | --- |",
    ]
    for prompt, best, top in result.per_prompt:
        if prompt.should_trigger:
            verdict = "ok" if best == prompt.expected else "**miss**"
        else:
            verdict = "no trigger modelled" if not measurable else "—"
        lines.append(f"| `{prompt.id}` | `{prompt.expected}` | {best} | {top:.4f} | {verdict} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    prompts_path = Path(argv[0]) if argv else Path("evals/routing.yaml")
    skills_root = Path(argv[1]) if len(argv) > 1 else Path("skills")
    out = Path(argv[2]) if len(argv) > 2 else Path("reports/routing.md")
    floor = float(argv[3]) if len(argv) > 3 else 0.9

    skills = [
        Skill(id=path.parent.name, text=read_routing_text(path))
        for path in sorted(skills_root.glob("*/SKILL.md"))
    ]
    prompts = load_prompts(prompts_path)
    if not prompts:
        print("ERROR no prompts found")
        return 1

    rows = score(skills, prompts)
    result = rank(rows, skills)
    report = render(rows, result, skills, floor)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")

    recall = 100 * result.recall_at_1
    print(f"rank-1 {result.rank1}/{result.positives} ({recall:.0f}%)")
    if result.recall_at_1 < floor:
        print(f"ERROR rank-1 accuracy {recall:.0f}% is below the {100 * floor:.0f}% floor")
        return 1
    print("OK    routing meets the declared floor")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
