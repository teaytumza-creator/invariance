"""Link extraction must understand markdown, not approximate it.

Each test corresponds to a false positive or false negative that an earlier
regex-only implementation produced.
"""

from __future__ import annotations

from tools.md_links import local_links, strip_code


def targets(text: str) -> list[str]:
    return [link.path for link in local_links(text)]


def test_simple_link():
    assert targets("See [the guide](references/guide.md) for details.") == [
        "references/guide.md"
    ]


def test_link_with_title_drops_the_title():
    """A title is markdown, not part of the path."""
    assert targets('[ref](references/x.md "Evidence")') == ["references/x.md"]


def test_link_with_single_quoted_title():
    assert targets("[ref](references/x.md 'Evidence')") == ["references/x.md"]


def test_anchor_only_link_is_ignored():
    assert targets("[jump](#section-two)") == []


def test_fragment_is_stripped_from_path():
    assert targets("[x](references/x.md#part-2)") == ["references/x.md"]


def test_query_is_stripped_from_path():
    assert targets("[x](references/x.md?raw=1)") == ["references/x.md"]


def test_http_link_is_ignored():
    assert targets("[site](https://example.invalid/page)") == []


def test_mailto_is_ignored():
    assert targets("[mail](mailto:a@b.invalid)") == []


def test_link_in_fenced_code_block_is_ignored():
    text = """
Real [a](a.md)

```markdown
[broken](does-not-exist.md)
```
"""
    assert targets(text) == ["a.md"]


def test_link_in_tilde_fenced_block_is_ignored():
    text = """
~~~
[broken](nope.md)
~~~
[good](b.md)
"""
    assert targets(text) == ["b.md"]


def test_link_in_inline_code_is_ignored():
    text = "Use `[x](fake.md)` to show a syntax example, then see [real](real.md)."
    assert targets(text) == ["real.md"]


def test_four_backtick_fence_contains_three_backtick_fence():
    text = """
````markdown
```python
print(1)
```
[inside](hidden.md)
````
[outside](shown.md)
"""
    assert targets(text) == ["shown.md"]


def test_reference_style_definition_is_picked_up():
    text = "Read [the guide][g].\n\n[g]: references/guide.md\n"
    assert targets(text) == ["references/guide.md"]


def test_line_numbers_are_accurate():
    text = "line one\n\n[x](a.md)\n"
    links = local_links(text)
    assert links[0].line == 3


def test_strip_code_preserves_line_count():
    text = "a\n```\nb\nc\n```\nd\n"
    assert strip_code(text).count("\n") == text.count("\n")


def test_multiple_links_on_one_line():
    assert targets("[a](a.md) and [b](b.md)") == ["a.md", "b.md"]


def test_angle_bracket_destination_may_contain_spaces():
    """CommonMark: only <...> destinations may contain spaces."""
    assert targets("[x](<assets/my file.png>)") == ["assets/my file.png"]


def test_bare_destination_with_space_is_not_a_link():
    """A bare destination cannot contain a space; this is not a link at all."""
    assert targets("[x](assets/my file.png)") == []
