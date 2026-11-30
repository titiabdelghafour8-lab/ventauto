from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml

from report import build as report_build
from report.manifest import ManifestError, load_manifest
from report.transform import (
    PAGE_BREAK,
    TransformError,
    assemble,
    prepare,
    raster_images,
    shift_headings,
    strip_comments,
    unlink_internal,
)

from .conftest import ROOT

# --- transformations -------------------------------------------------------------------------


def test_strip_comments() -> None:
    assert strip_comments("<!-- généré -->\n\n# Titre\n") == "# Titre\n"


def test_shift_headings_skips_code_fences() -> None:
    text = "# Un\n## Deux\n```\n# pas un titre\n```\n###### Six\n#hashtag"
    assert shift_headings(text, 1) == "## Un\n### Deux\n```\n# pas un titre\n```\n###### Six\n#hashtag"
    assert shift_headings(text, 0) == text


def test_unlink_internal_keeps_external_links() -> None:
    text = "Voir [L1](01-champ-etude.md), [la règle](../generated/regles.md#rg01) et [GitHub](https://github.com)."
    assert unlink_internal(text) == "Voir L1, la règle et [GitHub](https://github.com)."


def test_unlink_internal_leaves_images_and_code() -> None:
    text = "![MCD](../diagrams/mcd.svg)\n```\n[x](y.md)\n```"
    assert unlink_internal(text) == text


def test_raster_images(tmp_path: Path) -> None:
    (tmp_path / "actuel-mcd.png").write_bytes(b"png")
    out = raster_images("![MCD](../diagrams/actuel-mcd.svg) ![logo](https://x/y.png)", tmp_path)
    assert out == f"![MCD]({(tmp_path / 'actuel-mcd.png').as_posix()}){{width=100%}} ![logo](https://x/y.png)"


def test_raster_images_missing(tmp_path: Path) -> None:
    with pytest.raises(TransformError, match="image introuvable"):
        raster_images("![x](../diagrams/absent.svg)", tmp_path)


def test_prepare_chains_transformations(tmp_path: Path) -> None:
    text = "<!-- c -->\n# Règles\n\nVoir [L4](04.md).\n"
    assert prepare(text, images=tmp_path, shift=1) == "## Règles\n\nVoir L4.\n"


def test_assemble() -> None:
    source = assemble(["# Un\n"], ["## Annexe A\n"], metadata={"title": "Rapport", "lang": "fr-FR"})
    assert source.startswith("---\ntitle: Rapport\nlang: fr-FR\n---\n")
    assert source.index("# Un") < source.index("# Annexes") < source.index("## Annexe A")
    assert source.count('w:type="page"') == 2


def test_assemble_without_annexes() -> None:
    source = assemble(["# Un\n"], [], metadata={"title": "R"})
    assert "# Annexes" not in source
    assert PAGE_BREAK.strip() in source


# --- manifeste -------------------------------------------------------------------------------


def _manifest(tmp_path: Path, **overrides: Any) -> Path:
    (tmp_path / "docs").mkdir(exist_ok=True)
    (tmp_path / "docs" / "a.md").write_text("# A\n", encoding="utf-8")
    data: dict[str, Any] = {
        "title": "T",
        "subtitle": "S",
        "course": "C",
        "authors": ["X"],
        "date": "D",
        "output": "build/r.docx",
        "chapters": ["docs/a.md"],
    }
    data.update(overrides)
    path = tmp_path / "report" / "m.yaml"
    path.parent.mkdir(exist_ok=True)
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return path


def test_manifest_loads(tmp_path: Path) -> None:
    m = load_manifest(_manifest(tmp_path))
    assert m.chapters == (tmp_path / "docs" / "a.md",)
    assert m.annexes == ()
    assert m.documents == m.chapters
    assert m.output == tmp_path / "build" / "r.docx"


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"extra": 1}, "inconnue"),
        ({"chapters": []}, "vide"),
        ({"chapters": "docs/a.md"}, "liste"),
        ({"title": ""}, "'title' obligatoire"),
        ({"chapters": ["docs/absent.md"]}, "introuvable"),
    ],
)
def test_manifest_errors(tmp_path: Path, overrides: dict[str, Any], message: str) -> None:
    with pytest.raises(ManifestError, match=message):
        load_manifest(_manifest(tmp_path, **overrides))


def test_manifest_not_a_mapping(tmp_path: Path) -> None:
    path = tmp_path / "m.yaml"
    path.write_text("- a\n", encoding="utf-8")
    with pytest.raises(ManifestError, match="objet attendu"):
        load_manifest(path)


def test_manifest_unreadable(tmp_path: Path) -> None:
    with pytest.raises(ManifestError):
        load_manifest(tmp_path / "absent.yaml")


def test_project_manifest_lists_every_deliverable() -> None:
    m = load_manifest(ROOT / "report" / "etape1.yaml")
    written = sorted((ROOT / "docs" / "etape1").glob("[0-9][0-9]-*.md"))
    assert sorted(m.chapters) == written, "chaque livrable rédigé doit figurer dans le rapport"


# --- construction ----------------------------------------------------------------------------


def test_cli_without_pandoc(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(shutil, "which", lambda _: None)
    assert report_build.main(["build", "report/etape1.yaml"]) == 1
    assert "Pandoc introuvable" in capsys.readouterr().err


def test_cli_reports_manifest_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(shutil, "which", lambda _: "pandoc")
    assert report_build.main(["build", str(tmp_path / "absent.yaml")]) == 1
    assert "erreur" in capsys.readouterr().err


def test_render_failure_is_reported(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "dots").mkdir()
    m = load_manifest(_manifest(tmp_path, diagrams=["dots"]))
    with pytest.raises(TransformError, match="Graphviz"):
        report_build._render_pngs(m, tmp_path / "img")  # empty folder: nothing to render


@pytest.mark.skipif(shutil.which("pandoc") is None or shutil.which("dot") is None, reason="Pandoc et Graphviz requis")
def test_build_real_report(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from docx import Document

    m = load_manifest(ROOT / "report" / "etape1.yaml")
    m = type(m)(**{**m.__dict__, "output": tmp_path / "rapport.docx"})
    pandoc = shutil.which("pandoc")
    assert pandoc is not None
    output = report_build.build(m, pandoc=pandoc)

    doc = Document(str(output))
    styles = [p.style.name for p in doc.paragraphs]
    headings = [p.text for p in doc.paragraphs if p.style.name == "Heading 1"]
    assert headings[0] == "Introduction"
    assert "L5 — Synthèse et bilan de la situation actuelle" in headings
    assert headings[-1] == "Annexes"  # annex documents are demoted under it
    annexes = [p.text for p in doc.paragraphs if p.style.name == "Heading 2"]
    assert "Règles de gestion" in annexes
    images = sum(p.read_text(encoding="utf-8").count("](../diagrams/") for p in m.documents)
    assert len(doc.inline_shapes) == images  # every diagram of every chapter is embedded
    assert len(doc.tables) >= 20
    assert "Title" in styles
    assert any(p.text == m.course for p in doc.paragraphs)
    assert all(".md" not in p.text for p in doc.paragraphs)


@pytest.mark.skipif(shutil.which("pandoc") is None, reason="Pandoc requis")
def test_cover_and_toc_refresh(tmp_path: Path) -> None:
    from docx import Document

    from report.docx_style import finish

    pandoc = shutil.which("pandoc")
    assert pandoc is not None
    src, out = tmp_path / "r.md", tmp_path / "r.docx"
    src.write_text("---\ntitle: T\nsubtitle: S\nauthor: [A]\ndate: D\n---\n\n# Un\n", encoding="utf-8")
    import subprocess

    subprocess.run([pandoc, str(src), "-o", str(out), "--toc"], check=True)
    finish(out, course="Cours")
    doc = Document(str(out))
    texts = [p.text for p in doc.paragraphs]
    assert texts.index("Réalisé par") < texts.index("A") < texts.index("Cours") < texts.index("D")
    assert doc.settings.element.xpath("w:updateFields")


def test_finish_without_title_block(tmp_path: Path) -> None:
    from docx import Document

    from report.docx_style import finish

    path = tmp_path / "plain.docx"
    plain = Document()
    plain.add_paragraph("texte")
    plain.save(str(path))
    finish(path, course="Cours")
    assert "Cours" not in [p.text for p in Document(str(path)).paragraphs]


def test_proportional_tables() -> None:
    from report.transform import proportional_tables

    text = "Intro\n\n| Code | Description longue |\n|---|:---:|\n| A | Un texte \\| avec barre |\n\nFin"
    out = proportional_tables(text).split("\n")
    assert out[3] == "|------|:" + "-" * len("Un texte \\| avec barre") + ":|"  # short columns get 6 dashes
    assert out[0] == "Intro"
    assert proportional_tables("|---|\nsans en-tête") == "|---|\nsans en-tête"


def test_figure_sizing_and_orientation(tmp_path: Path) -> None:
    from PIL import Image

    from report.transform import orient_for_page, size_attribute

    wide, tall, square = tmp_path / "wide.png", tmp_path / "tall.png", tmp_path / "square.png"
    Image.new("RGB", (3000, 1000), "white").save(wide)
    Image.new("RGB", (1000, 3000), "white").save(tall)
    Image.new("RGB", (1000, 1000), "white").save(square)
    assert orient_for_page(wide)
    assert Image.open(wide).size == (1000, 3000)  # turned a quarter
    assert not orient_for_page(square)
    assert not orient_for_page(tall)
    assert size_attribute(tall) == "height=23cm"
    assert size_attribute(square) == "width=100%"
    broken = tmp_path / "broken.png"
    broken.write_bytes(b"png")
    assert size_attribute(broken) == "width=100%"
