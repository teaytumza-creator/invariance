"""Repository-level checks: links resolve, YAML parses, vendored dirs are skipped."""

from __future__ import annotations

from pathlib import Path

from tools.check_repo import main


def write(root: Path, rel: str, text: str = "") -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_valid_link_passes(tmp_path):
    write(tmp_path, "docs/guide.md", "back to [readme](../README.md)\n")
    write(tmp_path, "README.md", "see [guide](docs/guide.md)\n")
    assert main([str(tmp_path)]) == 0


def test_broken_link_fails(tmp_path):
    write(tmp_path, "README.md", "see [guide](docs/missing.md)\n")
    assert main([str(tmp_path)]) == 1


def test_link_escaping_repo_fails(tmp_path):
    write(tmp_path, "README.md", "see [outside](../../etc/passwd)\n")
    assert main([str(tmp_path)]) == 1


def test_link_with_title_resolves(tmp_path):
    write(tmp_path, "docs/guide.md", "x\n")
    write(tmp_path, "README.md", 'see [guide](docs/guide.md "Guide")\n')
    assert main([str(tmp_path)]) == 0


def test_link_inside_code_fence_is_ignored(tmp_path):
    write(tmp_path, "README.md", "```\n[broken](nope.md)\n```\n")
    assert main([str(tmp_path)]) == 0


def test_anchor_only_link_is_ignored(tmp_path):
    write(tmp_path, "README.md", "[jump](#install)\n")
    assert main([str(tmp_path)]) == 0


def test_invalid_yaml_fails(tmp_path):
    write(tmp_path, "config.yaml", "a: [1, 2\n")
    assert main([str(tmp_path)]) == 1


def test_duplicate_key_yaml_fails(tmp_path):
    write(tmp_path, "config.yaml", "a: 1\na: 2\n")
    assert main([str(tmp_path)]) == 1


def test_merge_key_yaml_passes(tmp_path):
    write(
        tmp_path,
        "config.yaml",
        "base: &b {x: 1}\nitem:\n  <<: *b\n  x: 2\n",
    )
    assert main([str(tmp_path)]) == 0


def test_vendored_directory_is_skipped(tmp_path):
    """A third-party file is not this repository's bug."""
    write(tmp_path, ".venv/lib/pkg/broken.yaml", "a: 1\na: 2\n")
    write(tmp_path, "README.md", "ok\n")
    assert main([str(tmp_path)]) == 0


def test_node_modules_is_skipped(tmp_path):
    write(tmp_path, "node_modules/pkg/broken.yml", "a: [1\n")
    assert main([str(tmp_path)]) == 0


def test_nested_vendored_directory_is_skipped(tmp_path):
    write(tmp_path, "sub/.venv/pkg/broken.yaml", "a: 1\na: 1\n")
    assert main([str(tmp_path)]) == 0


def test_workflows_directory_is_skipped(tmp_path):
    """Workflows legitimately use merge keys; structure is checked elsewhere."""
    write(tmp_path, ".github/workflows/ci.yml", "on: push\njobs:\n  a:\n    <<: {}\n")
    assert main([str(tmp_path)]) == 0


def test_non_utf8_yaml_fails_cleanly(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_bytes(b"\xff\xfe\x00a")
    assert main([str(tmp_path)]) == 1


def test_bom_prefixed_yaml_parses(tmp_path):
    write(tmp_path, "ok.yaml", "\ufeffa: 1\n")
    assert main([str(tmp_path)]) == 0


def test_repository_itself_is_clean():
    """The repository must satisfy its own checks."""
    root = Path(__file__).resolve().parents[1]
    assert main([str(root)]) == 0
