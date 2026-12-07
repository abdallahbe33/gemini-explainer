"""Helpers for cleaning raw text extracted from presentations."""

import re

_SPECIAL_CHARACTERS = {
    "\x0b": "\n",  # vertical tab: PowerPoint's line break inside a paragraph
    "\xa0": " ",  # non-breaking space
}
_HORIZONTAL_WHITESPACE = re.compile(r"[ \t]+")


def clean_text(raw: str) -> str:
    """Normalize whitespace in raw text.

    Replaces special characters, collapses repeated spaces and tabs,
    strips every line and removes empty lines.
    """
    text = raw
    for special, replacement in _SPECIAL_CHARACTERS.items():
        text = text.replace(special, replacement)

    lines = (_HORIZONTAL_WHITESPACE.sub(" ", line).strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)
