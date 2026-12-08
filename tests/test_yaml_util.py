"""Merge keys must work; explicit duplicate keys must not.

Every case here is a bug that shipped in an earlier version of this repository,
where the duplicate-key check ran after merge-key expansion and therefore
rejected valid GitHub Actions workflows while accepting nothing extra.
"""

from __future__ import annotations

import pytest
import yaml

from tools.yaml_util import load


def test_plain_mapping_loads():
    assert load("a: 1\nb: two\n") == {"a": 1, "b": "two"}


def test_explicit_duplicate_key_is_rejected():
    with pytest.raises(yaml.YAMLError, match="duplicate key"):
        load("a: 1\na: 2\n")


def test_duplicate_key_reports_all_offenders():
    with pytest.raises(yaml.YAMLError, match=r"\['a', 'b'\]"):
        load("a: 1\nb: 1\na: 2\nb: 2\n")


def test_merge_key_is_supported():
    text = """
defaults: &defaults
  runs-on: ubuntu-latest
  timeout-minutes: 5
job:
  <<: *defaults
  timeout-minutes: 10
"""
    data = load(text)
    assert data["job"]["runs-on"] == "ubuntu-latest"
    assert data["job"]["timeout-minutes"] == 10


def test_merge_key_then_override_is_not_a_duplicate():
    """The exact workflow pattern that broke the previous validator."""
    text = """
x-defaults: &defaults
  runs-on: ubuntu-latest
  timeout-minutes: 5
jobs:
  a:
    <<: *defaults
    runs-on: ubuntu-22.04
    steps:
      - run: echo hi
"""
    data = load(text)
    assert data["jobs"]["a"]["runs-on"] == "ubuntu-22.04"


def test_merge_of_multiple_anchors():
    text = """
one: &one {a: 1}
two: &two {b: 2}
merged:
  <<: [*one, *two]
"""
    assert load(text)["merged"] == {"a": 1, "b": 2}


def test_invalid_yaml_raises():
    with pytest.raises(yaml.YAMLError):
        load("a: [1, 2\n")


def test_empty_document_returns_none():
    assert load("") is None


def test_unicode_roundtrip():
    assert load("คำ: ค่า\nother: ok\n") == {"คำ": "ค่า", "other": "ok"}
