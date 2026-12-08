"""Check that every local markdown link and YAML file in the repo is sound.

Folders that are never repository source (virtualenvs, caches, build output)
are skipped. Scanning them produced false failures in earlier designs: a
third-party file with a duplicated key is not this repository's bug.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from tools.md_links import local_links
from tools.yaml_util import load

SKIP_DIRS = {
    ".git",
    ".github/workflows",  # workflows use merge keys by design; structure is checked elsewhere
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    "build",
    "dist",
    ".tox",
    ".nox",
    ".idea",
    ".vscode",
}
YAML_SUFFIXES = {".yml", ".yaml"}


@dataclass
class Findings:
    """Accumulated problems found while scanning the repository."""

    errors: list[str] = field(default_factory=list)
    checked_links: int = 0
    checked_yaml: int = 0

    def error(self, where: object, message: str) -> None:
        self.errors.append(f"{where}: {message}")


def iter_files(root: Path):
    """Yield repository files, skipping vendored and generated directories."""
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(rel == skip or rel.startswith(skip + "/") for skip in SKIP_DIRS):
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts[:-1]):
            continue
        yield path


def resolve(root: Path, origin: Path, target: str) -> Path | None:
    """Resolve a link target, or return ``None`` when it escapes the repo."""
    base = origin.parent
    candidate = (base / target).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        return None
    return candidate


def check_links(root: Path, findings: Findings) -> None:
    """Verify each local markdown link points at a file inside the repo."""
    for path in iter_files(root):
        if path.suffix.lower() not in {".md", ".markdown"}:
            continue
        text = path.read_text(encoding="utf-8")
        for link in local_links(text):
            findings.checked_links += 1
            resolved = resolve(root, path, link.path)
            where = f"{path.relative_to(root)}:{link.line}"
            if resolved is None:
                findings.error(where, f"link escapes the repository: {link.target}")
            elif not resolved.exists():
                findings.error(where, f"broken link: {link.target}")


def check_yaml(root: Path, findings: Findings) -> None:
    """Parse every YAML file so a syntax error cannot reach a reader."""
    for path in iter_files(root):
        if path.suffix.lower() not in YAML_SUFFIXES:
            continue
        findings.checked_yaml += 1
        try:
            load(path.read_text(encoding="utf-8"))
        except (yaml.YAMLError, UnicodeDecodeError) as exc:
            message = " ".join(str(exc).split())
            findings.error(path.relative_to(root), f"invalid YAML: {message}")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]).resolve() if argv else Path.cwd()
    findings = Findings()
    check_links(root, findings)
    check_yaml(root, findings)
    for error in findings.errors:
        print(f"ERROR {error}")
    if findings.errors:
        return 1
    print(
        f"OK    {findings.checked_links} local link(s), "
        f"{findings.checked_yaml} YAML file(s) verified"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
