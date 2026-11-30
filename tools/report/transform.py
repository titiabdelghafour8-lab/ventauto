"""Turn the repository's Markdown documents into one Pandoc source for the report.

The documents are written to be read on GitHub (relative links between files,
SVG diagrams); the report needs self-contained text (no inter-file links),
raster images and a consistent heading hierarchy.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from pathlib import Path

PAGE_BREAK = '\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'

_FENCE = re.compile(r"^(```|~~~)")
_COMMENT = re.compile(r"<!--.*?-->\s*", re.S)
_HEADING = re.compile(r"^(#{1,6})(\s)")
_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)(\{[^}]*\})?")
_LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")
_EXTERNAL = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)


class TransformError(Exception):
    pass


def _outside_fences(text: str, fn: Callable[[str], str]) -> str:
    """Apply ``fn`` to every line that is not inside a fenced code block."""
    out: list[str] = []
    in_fence = False
    for line in text.split("\n"):
        if _FENCE.match(line):
            in_fence = not in_fence
            out.append(line)
        else:
            out.append(line if in_fence else fn(line))
    return "\n".join(out)


def strip_comments(text: str) -> str:
    return _COMMENT.sub("", text)


def shift_headings(text: str, by: int) -> str:
    """Demote headings by ``by`` levels (capped at level 6)."""
    if by == 0:
        return text

    def shift(line: str) -> str:
        return _HEADING.sub(lambda m: "#" * min(6, len(m.group(1)) + by) + m.group(2), line)

    return _outside_fences(text, shift)


def unlink_internal(text: str) -> str:
    """Keep the text of links to other repository files; keep external links."""

    def repl(m: re.Match[str]) -> str:
        label, target = m.group(1), m.group(2)
        return m.group(0) if _EXTERNAL.match(target) else label

    return _outside_fences(text, lambda line: _LINK.sub(repl, line))


def raster_images(text: str, images: Path) -> str:
    """Point diagram references to their PNG rendering, sized to the text width."""

    def repl(m: re.Match[str]) -> str:
        alt, target = m.group(1), m.group(2)
        if _EXTERNAL.match(target):
            return m.group(0)
        png = images / f"{Path(target).stem}.png"
        if not png.exists():
            raise TransformError(f"image introuvable pour '{target}' : {png}")
        return f"![{alt}]({png.as_posix()}){{width=100%}}"

    return _outside_fences(text, lambda line: _IMAGE.sub(repl, line))


def prepare(text: str, *, images: Path, shift: int = 0) -> str:
    return raster_images(unlink_internal(shift_headings(strip_comments(text), shift)), images).strip() + "\n"


def assemble(
    chapters: Iterable[str],
    annexes: Iterable[str],
    *,
    metadata: dict[str, object],
) -> str:
    """Single Pandoc Markdown source: metadata block, chapters, then annexes."""
    import yaml

    parts = ["---\n" + yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False) + "---\n"]
    parts += [chapter + PAGE_BREAK for chapter in chapters]
    annex_list = list(annexes)
    if annex_list:
        parts.append("# Annexes\n")
        parts += [annex + PAGE_BREAK for annex in annex_list]
    return "\n".join(parts).rstrip() + "\n"
