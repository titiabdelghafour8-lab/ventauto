"""Turn the repository's Markdown documents into one Pandoc source for the report.

The documents are written to be read on GitHub (relative links between files,
SVG diagrams); the report needs self-contained text (no inter-file links),
raster images and a consistent heading hierarchy.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from pathlib import Path

from PIL import Image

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
        return f"![{alt}]({png.as_posix()}){{{size_attribute(png)}}}"

    return _outside_fences(text, lambda line: _IMAGE.sub(repl, line))


_SEPARATOR = re.compile(r"^\|(\s*:?-+:?\s*\|)+\s*$")
_CELL_SPLIT = re.compile(r"(?<!\\)\|")


def _cells(line: str) -> list[str]:
    return [c.strip() for c in _CELL_SPLIT.split(line.strip())[1:-1]]


def proportional_tables(text: str, *, cap: int = 40) -> str:
    """Rewrite pipe-table separators so that dash counts follow the column contents.

    Pandoc sizes Word table columns from the separator line; equal ``---`` separators give
    every column the same width, which wraps short codes letter by letter.
    """
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if i == 0 or not _SEPARATOR.match(line) or not lines[i - 1].lstrip().startswith("|"):
            continue
        block = [lines[i - 1]]
        j = i + 1
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            block.append(lines[j])
            j += 1
        specs = _cells(line)
        rows = [_cells(row) for row in block]
        new = []
        for k, spec in enumerate(specs):
            width = min(cap, max([6, *(len(r[k]) for r in rows if k < len(r))]))
            left, right = spec.startswith(":"), spec.endswith(":")
            new.append((":" if left else "") + "-" * width + (":" if right else ""))
        lines[i] = "|" + "|".join(new) + "|"
    return "\n".join(lines)


PAGE_W_CM, PAGE_H_CM = 16.6, 23.0  # A4 text area left for a figure and its caption


def size_attribute(png: Path) -> str:
    """Fit the figure to the text area: by width, or by height when it is taller than the page."""
    try:
        with Image.open(png) as im:
            width, height = im.size
    except OSError:
        return "width=100%"
    # Keep short process diagrams upright and near their native print size (160 dpi).
    if png.stem.startswith(("futur-goe-p", "futur-mct-p")) and png.stem[-1] in "3456":
        return f"width={min(16.3, width * 2.54 / 160, 15 * width / height):.2f}cm"
    if height / width > PAGE_H_CM / PAGE_W_CM:
        return f"height={PAGE_H_CM:.0f}cm"
    if png.stem.startswith(("futur-mct-", "futur-goe-")):
        return "width=16.3cm"
    return "width=100%"


def orient_for_page(png: Path, *, gain: float = 1.05) -> bool:
    """Turn a wide figure a quarter turn (to read from the right) when it then prints larger."""
    with Image.open(png) as im:
        width, height = im.size
        upright = min(PAGE_W_CM / width, PAGE_H_CM / height)
        turned = min(PAGE_W_CM / height, PAGE_H_CM / width)
        if turned <= upright * gain:
            return False
        rotated = im.rotate(90, expand=True)
    rotated.save(png)
    return True


def prepare(text: str, *, images: Path, shift: int = 0) -> str:
    text = proportional_tables(shift_headings(strip_comments(text), shift))
    return raster_images(unlink_internal(text), images).strip() + "\n"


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
