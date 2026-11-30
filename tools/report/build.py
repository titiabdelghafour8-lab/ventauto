"""Build a Word report from a manifest: ``python -m report build report/etape1.yaml``."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from merise import cli as merise_cli

from .docx_style import finish
from .manifest import Manifest, ManifestError, load_manifest
from .transform import TransformError, assemble, orient_for_page, prepare


def _render_pngs(manifest: Manifest, images: Path) -> None:
    if not manifest.diagrams:
        return
    args = ["render", *map(str, manifest.diagrams), "-o", str(images), "--formats", "png"]
    if merise_cli.main(args) != 0:
        raise TransformError("rendu des diagrammes impossible (Graphviz requis)")
    for png in sorted(images.glob("*.png")):
        orient_for_page(png)


def source_markdown(manifest: Manifest, images: Path) -> str:
    def read(path: Path, shift: int) -> str:
        return prepare(path.read_text(encoding="utf-8"), images=images, shift=shift)

    metadata: dict[str, object] = {
        "title": manifest.title,
        "subtitle": manifest.subtitle,
        "author": list(manifest.authors),
        "date": manifest.date,
        "lang": "fr-FR",
        "toc-title": "Table des matières",
    }
    return assemble(
        (read(p, 0) for p in manifest.chapters),
        (read(p, 1) for p in manifest.annexes),
        metadata=metadata,
    )


def build(manifest: Manifest, *, pandoc: str) -> Path:
    work = manifest.output.parent / ".work"
    images = work / "img"
    images.mkdir(parents=True, exist_ok=True)
    _render_pngs(manifest, images)

    source = work / "rapport.md"
    source.write_text(source_markdown(manifest, images), encoding="utf-8", newline="\n")
    manifest.output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            pandoc,
            str(source),
            "-o",
            str(manifest.output),
            "--toc",
            "--toc-depth=2",
            "--from=markdown+pipe_tables+raw_attribute",
            "--resource-path",
            str(work),
        ],
        check=True,
    )
    finish(manifest.output, course=manifest.course)
    return manifest.output


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="report", description="Génération du rapport Word")
    sub = parser.add_subparsers(dest="command", required=True)
    p_build = sub.add_parser("build", help="construire le rapport décrit par un manifeste")
    p_build.add_argument("manifest", type=Path)
    args = parser.parse_args(argv)

    pandoc = shutil.which("pandoc")
    if pandoc is None:
        print("Pandoc introuvable dans le PATH.", file=sys.stderr)
        return 1
    try:
        output = build(load_manifest(args.manifest), pandoc=pandoc)
    except (ManifestError, TransformError) as exc:
        print(f"erreur : {exc}", file=sys.stderr)
        return 1
    print(f"rapport : {output}")
    return 0
