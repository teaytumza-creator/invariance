"""Validate an Agent Skills package against the published specification.

Scope: structure and wording hygiene only. Nothing here judges whether the
instructions work. That requires running the scenarios against a real runtime.

Spec: https://agentskills.io/specification
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from tools.yaml_util import load

SKILL_FILE = "SKILL.md"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ALLOWED_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
REQUIRED_KEYS = {"name", "description"}
MAX_NAME = 64
MAX_DESCRIPTION = 1024
MAX_COMPATIBILITY = 500
MAX_BODY_LINES = 500


@dataclass
class Report:
    """Collected problems for one skill directory."""

    skill: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def error(self, message: str) -> None:
        self.errors.append(f"{self.skill}: {message}")

    def warn(self, message: str) -> None:
        self.warnings.append(f"{self.skill}: {message}")


def split_frontmatter(text: str) -> tuple[str | None, str]:
    """Return ``(frontmatter_text, body)`` or ``(None, text)``.

    A byte-order mark is stripped before the check: editors add it silently and
    it would otherwise push the opening ``---`` off the first line.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return None, text
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "".join(lines[1:index]), "".join(lines[index + 1 :])
    return None, text


def check_frontmatter(report: Report, meta: object, folder: str) -> None:
    """Check the frontmatter mapping against the specification."""
    if not isinstance(meta, dict):
        report.error("frontmatter must be a mapping")
        return

    missing = REQUIRED_KEYS - set(meta)
    if missing:
        report.error(f"frontmatter missing required key(s): {sorted(missing)}")

    unknown = set(meta) - ALLOWED_KEYS
    if unknown:
        report.error(f"frontmatter has non-spec key(s): {sorted(unknown)}")

    name = meta.get("name")
    if not isinstance(name, str) or not name:
        report.error("name must be a non-empty string")
    else:
        if len(name) > MAX_NAME:
            report.error(f"name is {len(name)} characters, limit is {MAX_NAME}")
        if not NAME_RE.match(name):
            report.error("name must be lowercase alphanumeric words joined by single hyphens")
        if name != folder:
            report.error(f"name {name!r} must match the directory name {folder!r}")

    description = meta.get("description")
    if not isinstance(description, str) or not description.strip():
        report.error("description must be a non-empty string")
    elif len(description) > MAX_DESCRIPTION:
        report.error(
            f"description is {len(description)} characters, limit is {MAX_DESCRIPTION}"
        )

    compatibility = meta.get("compatibility")
    if compatibility is not None:
        if not isinstance(compatibility, str) or not compatibility.strip():
            report.error("compatibility must be a non-empty string when present")
        elif len(compatibility) > MAX_COMPATIBILITY:
            report.error(
                f"compatibility is {len(compatibility)} characters, "
                f"limit is {MAX_COMPATIBILITY}"
            )

    metadata = meta.get("metadata")
    if metadata is not None and not isinstance(metadata, dict):
        report.error("metadata must be a mapping when present")


def check_skill(skill_dir: Path) -> Report:
    """Validate one skill directory. Missing directories are an error."""
    report = Report(skill=skill_dir.name)
    skill_file = skill_dir / SKILL_FILE
    if not skill_file.is_file():
        report.error(f"missing {SKILL_FILE}")
        return report

    text = skill_file.read_text(encoding="utf-8")
    raw, body = split_frontmatter(text)
    if raw is None:
        report.error(f"{SKILL_FILE} must start with a --- delimited frontmatter block")
        return report

    try:
        meta = load(raw)
    except yaml.YAMLError as exc:
        report.error(f"frontmatter is not valid YAML: {exc}")
        return report

    check_frontmatter(report, meta, skill_dir.name)

    body_lines = body.count("\n")
    if body_lines > MAX_BODY_LINES:
        report.warn(
            f"{SKILL_FILE} body is {body_lines} lines; the specification recommends "
            f"staying under {MAX_BODY_LINES} and moving detail into references/"
        )

    return report


def check_tree(skills_root: Path) -> list[Report]:
    """Validate every skill directory under ``skills_root``."""
    if not skills_root.is_dir():
        return [Report(skill=str(skills_root), errors=[f"{skills_root}: not a directory"])]
    reports = [
        check_skill(path)
        for path in sorted(skills_root.iterdir())
        if path.is_dir() and not path.name.startswith(".")
    ]
    if not reports:
        return [Report(skill=str(skills_root), errors=["no skill directories found"])]
    return reports


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]) if argv else Path("skills")
    reports = check_tree(root)
    for report in reports:
        for warning in report.warnings:
            print(f"WARN  {warning}")
        for error in report.errors:
            print(f"ERROR {error}")
    if any(not report.ok for report in reports):
        return 1
    print(f"OK    {len(reports)} skill(s) conform to the specification")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
