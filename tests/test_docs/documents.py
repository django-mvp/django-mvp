"""Finding the documents that describe the package as it is now, and reading them.

History is left out on purpose: the changelog, each feature's research and
decision records, planning notes and the decisions of superseded ADRs describe the
package as it was.
"""

import re
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]

#: Documents that describe what the package was, so they may name what is gone.
HISTORY = (
    "CHANGELOG.md",
    "changelog.d/",
    "specs/*/research.md",
    "specs/*/decisions.md",
    "specs/*/planning-notes.md",
    "specs/*/tasks.md",
    "specs/*/plan.md",
    "specs/*/checklists/",
    "docs/adr/",
    "AGENTS.md",
    "worktrees/",
)

FENCE = re.compile(r"^(```|~~~)", re.MULTILINE)


def is_history(path: Path) -> bool:
    """Return whether a document describes the package as it was."""
    relative = path.relative_to(ROOT).as_posix()
    return any(
        relative.startswith(pattern) if pattern.endswith("/") else path.match(pattern)
        for pattern in HISTORY
    )


def current_documents() -> list[Path]:
    """Every Markdown document that describes the package as it is now."""
    found = [
        path
        for path in ROOT.rglob("*.md")
        if not {"node_modules", ".venv", "worktrees", ".git", ".github"}
        & set(path.relative_to(ROOT).parts)
        and not is_history(path)
    ]
    return sorted(found)


def text_without_fences(text: str) -> str:
    """Return the text with the fenced code blocks taken out."""
    parts = re.split(r"^(?:```|~~~).*?^(?:```|~~~)\s*$", text, flags=re.M | re.S)
    return "\n".join(parts)


class Block(NamedTuple):
    """A fenced block: the language on its opening fence, and what it holds."""

    language: str
    source: str


def code_blocks(text: str) -> Iterator[Block]:
    """Yield each fenced block of a document."""
    for match in re.finditer(
        r"^(?:```|~~~)(\w*)[^\n]*\n(.*?)^(?:```|~~~)\s*$", text, re.M | re.S
    ):
        yield Block(match.group(1), match.group(2))


def anchor(heading: str) -> str:
    """Return the anchor GitHub gives a heading."""
    text = re.sub(r"`", "", heading.strip().lower())
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors(text: str) -> set[str]:
    """Return every anchor a document defines, with GitHub's numbered repeats."""
    seen: dict[str, int] = {}
    found = set()
    for line in text_without_fences(text).splitlines():
        match = re.match(r"#{1,6}\s+(.*?)\s*#*$", line)
        if not match:
            continue
        base = anchor(match.group(1))
        count = seen.get(base, 0)
        seen[base] = count + 1
        found.add(base if count == 0 else f"{base}-{count}")
    return found
