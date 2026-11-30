"""Every relative link and image in the Markdown documentation must resolve."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from .conftest import ROOT

LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
DOCS = sorted(p for p in ROOT.rglob("*.md") if not {".git", ".pytest_cache", "build"} & set(p.parts))


def _targets(md: Path) -> list[str]:
    text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
    return [t for t in LINK.findall(text) if not re.match(r"^[a-z]+:", t) and not t.startswith("#")]


@pytest.mark.parametrize("md", DOCS, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_relative_links_resolve(md: Path) -> None:
    broken = [t for t in _targets(md) if not (md.parent / t.split("#")[0]).exists()]
    assert broken == []


def test_docs_are_discovered() -> None:
    assert len(DOCS) >= 10
