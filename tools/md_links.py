"""Markdown scanning that understands what is and is not a real link.

Three failure modes are handled explicitly, each of which an earlier
regex-only implementation got wrong:

1. ``[text](target "title")`` — the title is not part of the path, and it may
   be single-quoted, double-quoted, or parenthesised.
2. ``[text](<path with spaces>)`` — angle-bracket destinations may contain
   spaces and must not be truncated at the first space.
3. ``[text](target)`` inside a fenced code block or inline code — an example,
   not a link.

Matching is done with a small scanner rather than one regex, because a regex
that handles all three cases becomes unreadable and untestable.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(`+)(?:(?!\1).)+?\1", re.S)
REF_DEFINITION = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(\S+)", re.M)
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


@dataclass(frozen=True)
class Link:
    """A local markdown link found in a document."""

    target: str
    line: int

    @property
    def path(self) -> str:
        """The link target with any ``#fragment`` or ``?query`` removed."""
        return self.target.split("#", 1)[0].split("?", 1)[0]


def strip_code(text: str) -> str:
    """Replace fenced and inline code with whitespace, preserving line count."""
    out: list[str] = []
    fence: str | None = None
    for line in text.splitlines(keepends=True):
        match = FENCE.match(line)
        if fence is None:
            if match:
                fence = match.group(1)
                out.append("\n" if line.endswith("\n") else "")
                continue
            out.append(line)
        else:
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence):
                fence = None
            out.append("\n" if line.endswith("\n") else "")
    return INLINE_CODE.sub(" ", "".join(out))


def _read_destination(text: str, start: int) -> tuple[str, int] | None:
    """Read a link destination beginning at ``start`` (just after ``(``).

    Returns ``(destination, index_after_destination)`` or ``None`` when the
    parenthesised span is malformed.
    """
    index = start
    length = len(text)
    while index < length and text[index] in " \t":
        index += 1

    if index < length and text[index] == "<":
        close = text.find(">", index + 1)
        if close == -1:
            return None
        return text[index + 1 : close], close + 1

    # Bare destination: read until unescaped whitespace or the closing paren.
    begin = index
    depth = 0
    while index < length:
        char = text[index]
        if char == "\\" and index + 1 < length:
            index += 2
            continue
        if char == "(":
            depth += 1
        elif char == ")":
            if depth == 0:
                break
            depth -= 1
        elif char in " \t\n" and depth == 0:
            break
        index += 1
    if index == begin:
        return None
    return text[begin:index], index


def _skip_title(text: str, index: int) -> int | None:
    """Skip an optional link title, returning the index of the closing paren."""
    length = len(text)
    while index < length and text[index] in " \t\n":
        index += 1
    if index < length and text[index] in "\"'(":
        opener = text[index]
        closer = ")" if opener == "(" else opener
        close = text.find(closer, index + 1)
        if close == -1:
            return None
        index = close + 1
        while index < length and text[index] in " \t\n":
            index += 1
    if index < length and text[index] == ")":
        return index + 1
    return None


def iter_links(text: str):
    """Yield ``(target, position)`` for every inline markdown link."""
    index = 0
    length = len(text)
    while index < length:
        bracket = text.find("](", index)
        if bracket == -1:
            return
        # An image is `![alt](src)`; the same destination rules apply.
        parsed = _read_destination(text, bracket + 2)
        if parsed is None:
            index = bracket + 2
            continue
        target, after = parsed
        close = _skip_title(text, after)
        if close is None:
            index = bracket + 2
            continue
        yield target, bracket
        index = close


def local_links(text: str) -> list[Link]:
    """Return every local (non-URL, non-anchor) link in a markdown document."""
    body = strip_code(text)
    found: list[Link] = []
    for target, position in iter_links(body):
        if not target or target.startswith("#") or SCHEME.match(target):
            continue
        line = body.count("\n", 0, position) + 1
        found.append(Link(target=target, line=line))
    for match in REF_DEFINITION.finditer(body):
        target = match.group(1)
        if target.startswith("#") or SCHEME.match(target):
            continue
        line = body.count("\n", 0, match.start()) + 1
        found.append(Link(target=target, line=line))
    return found
