"""Post-processing of the Pandoc DOCX: cover page, table borders, page layout.

Pandoc writes semantic Word styles; the finishing touches that Pandoc cannot
express from Markdown are applied here with python-docx.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ACCENT = RGBColor(0x33, 0x5C, 0x99)
HEADER_FILL = "DBE7F5"
BORDER = "8A8A8A"


def _set_borders(table: object) -> None:
    tbl_pr = table._tbl.tblPr  # type: ignore[attr-defined]
    for old in tbl_pr.findall(qn("w:tblBorders")):
        tbl_pr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), BORDER)
        borders.append(el)
    tbl_pr.append(borders)


def _shade_header(table: object) -> None:
    rows = table.rows  # type: ignore[attr-defined]
    if not rows:
        return
    for cell in rows[0].cells:
        tc_pr = cell._tc.get_or_add_tcPr()
        shading = OxmlElement("w:shd")
        shading.set(qn("w:val"), "clear")
        shading.set(qn("w:fill"), HEADER_FILL)
        tc_pr.append(shading)
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.bold = True


def _page_break_after(paragraph: object) -> None:
    paragraph.add_run().add_break(WD_BREAK.PAGE)  # type: ignore[attr-defined]


def finish(docx_path: Path, *, course: str) -> None:
    doc = Document(str(docx_path))

    for section in doc.sections:
        section.page_height, section.page_width = Cm(29.7), Cm(21.0)
        section.left_margin = section.right_margin = Cm(2.2)
        section.top_margin = section.bottom_margin = Cm(2.0)

    styles = doc.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(10.5)
    for level in range(1, 4):
        name = f"Heading {level}"
        if name in [s.name for s in styles]:
            styles[name].font.color.rgb = ACCENT

    for table in doc.tables:
        _set_borders(table)
        _shade_header(table)
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.size = Pt(9)

    _cover(doc, course)
    _update_fields_on_open(doc)
    doc.core_properties.language = "fr-FR"
    doc.save(str(docx_path))


def _first(doc: object, style: str) -> object | None:
    paragraphs = doc.paragraphs  # type: ignore[attr-defined]
    return next((p for p in paragraphs if p.style is not None and p.style.name == style), None)


def _cover(doc: object, course: str) -> None:
    """Title block laid out as a cover page, followed by a page break before the table of contents."""
    title, subtitle = _first(doc, "Title"), _first(doc, "Subtitle")
    author, date = _first(doc, "Author"), _first(doc, "Date")
    if title is None or date is None:
        return
    title.paragraph_format.space_before = Cm(6)  # type: ignore[attr-defined]
    for run in title.runs:  # type: ignore[attr-defined]
        run.font.size, run.font.color.rgb, run.bold = Pt(30), ACCENT, True
    if subtitle is not None:
        subtitle.paragraph_format.space_after = Cm(3)  # type: ignore[attr-defined]
        for run in subtitle.runs:  # type: ignore[attr-defined]
            run.font.size = Pt(15)
    if author is not None:
        label = author.insert_paragraph_before("Réalisé par")  # type: ignore[attr-defined]
        label.style = author.style  # type: ignore[attr-defined]
        label.runs[0].bold = True
    course_par = date.insert_paragraph_before(course)  # type: ignore[attr-defined]
    course_par.style = date.style  # type: ignore[attr-defined]
    course_par.paragraph_format.space_before = Cm(4)
    _page_break_after(date)


def _update_fields_on_open(doc: object) -> None:
    """Ask Word to refresh fields (table of contents, page numbers) when the document is opened."""
    settings = doc.settings.element  # type: ignore[attr-defined]
    if settings.find(qn("w:updateFields")) is None:
        flag = OxmlElement("w:updateFields")
        flag.set(qn("w:val"), "true")
        settings.append(flag)
