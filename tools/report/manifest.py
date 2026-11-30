"""Report manifest: which documents make up a report, in which order."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


class ManifestError(Exception):
    pass


@dataclass(frozen=True)
class Manifest:
    title: str
    subtitle: str
    course: str
    authors: tuple[str, ...]
    date: str
    output: Path
    chapters: tuple[Path, ...]
    annexes: tuple[Path, ...]
    diagrams: tuple[Path, ...]
    root: Path

    @property
    def documents(self) -> tuple[Path, ...]:
        return self.chapters + self.annexes


_KEYS = {"title", "subtitle", "course", "authors", "date", "output", "chapters", "annexes", "diagrams"}


def _strings(data: dict[str, Any], key: str, *, required: bool = True) -> tuple[str, ...]:
    value = data.get(key, [] if not required else None)
    if value is None or not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ManifestError(f"'{key}' doit être une liste de textes")
    if required and not value:
        raise ManifestError(f"'{key}' ne peut pas être vide")
    return tuple(value)


def _string(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ManifestError(f"'{key}' obligatoire (texte)")
    return value.strip()


def load_manifest(path: Path) -> Manifest:
    """Load and check a manifest; paths are resolved against the repository root (its parent's parent)."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ManifestError(f"{path}: {exc}") from None
    if not isinstance(data, dict):
        raise ManifestError(f"{path}: objet attendu")
    unknown = sorted(set(data) - _KEYS)
    if unknown:
        raise ManifestError(f"{path}: clé(s) inconnue(s) : {', '.join(unknown)}")

    root = path.resolve().parent.parent
    chapters = tuple(root / p for p in _strings(data, "chapters"))
    annexes = tuple(root / p for p in _strings(data, "annexes", required=False))
    diagrams = tuple(root / p for p in _strings(data, "diagrams", required=False))
    missing = [str(p.relative_to(root)) for p in (*chapters, *annexes, *diagrams) if not p.exists()]
    if missing:
        raise ManifestError(f"{path}: introuvable(s) : {', '.join(missing)}")
    return Manifest(
        title=_string(data, "title"),
        subtitle=_string(data, "subtitle"),
        course=_string(data, "course"),
        authors=_strings(data, "authors"),
        date=_string(data, "date"),
        output=root / _string(data, "output"),
        chapters=chapters,
        annexes=annexes,
        diagrams=diagrams,
        root=root,
    )
