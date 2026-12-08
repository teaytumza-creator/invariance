"""YAML loading that rejects duplicate keys but still supports merge keys.

Standard ``yaml.safe_load`` silently keeps the last duplicate key. That hides
real authoring mistakes. The naive fix — counting keys after
``flatten_mapping`` — breaks every workflow that uses ``<<: *defaults``,
because the merged keys then appear twice by design.

This loader separates the two cases:

* a key written twice *explicitly* is an error;
* a key inherited through ``<<:`` and then overridden is legal.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

import yaml
from yaml.constructor import ConstructorError

MERGE_TAG = "tag:yaml.org,2002:merge"


class DuplicateKeyLoader(yaml.SafeLoader):
    """SafeLoader that errors on explicitly duplicated mapping keys."""


def _construct_mapping(
    loader: DuplicateKeyLoader, node: yaml.MappingNode, deep: bool = False
) -> dict[Any, Any]:
    explicit: list[Any] = []
    for key_node, _value_node in node.value:
        if key_node.tag == MERGE_TAG:
            continue
        explicit.append(loader.construct_object(key_node, deep=deep))

    duplicates = [key for key, count in Counter(explicit).items() if count > 1]
    if duplicates:
        raise ConstructorError(
            "while constructing a mapping",
            node.start_mark,
            f"duplicate key(s) {duplicates!r}",
            node.start_mark,
        )

    loader.flatten_mapping(node)
    result: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


DuplicateKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping
)


def load(text: str) -> Any:
    """Parse YAML text, raising ``yaml.YAMLError`` on any problem."""
    return yaml.load(text, Loader=DuplicateKeyLoader)  # noqa: S506 - SafeLoader subclass


def load_file(path) -> Any:
    """Parse a UTF-8 YAML file."""
    return load(path.read_text(encoding="utf-8"))
