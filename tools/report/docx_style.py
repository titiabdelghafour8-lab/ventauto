"""Post-processing of the Pandoc DOCX: cover page, table borders, page layout.

Pandoc writes semantic Word styles; the finishing touches that Pandoc cannot
express from Markdown are applied here with python-docx.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ACCENT = RGBColor.from_string("762E3B")
INK = RGBColor.from_string("302C29")
HEADER_FILL = "E9E4DC"
BORDER = "B7AFA4"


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


def _paginate(doc: Any) -> None:
    # A separate break paragraph can spill onto a blank page after a full table.
    for p in doc.paragraphs:
        # Keep the process tables separate from the MCT event dictionary.
        if p.style.name == "Heading 1" or (p.style.name == "Heading 3" and p.text.startswith(("P1 — ", "P4 — "))):
            p.paragraph_format.page_break_before = True
        if p.style.name in ("Captioned Figure", "Image Caption"):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = p.style.name == "Captioned Figure"
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
        if p.text.strip() or not p._p.xpath('./w:r/w:br[@w:type="page"]'):
            continue
        following = p._p.getnext()
        if following is None or following.tag not in (qn("w:p"), qn("w:sectPr")):
            continue
        if following.tag == qn("w:p"):
            following.get_or_add_pPr().get_or_add_pageBreakBefore().val = True
        p._p.getparent().remove(p._p)


def _fit_table(table: Any) -> None:
    # Center the outer border, not the text of the first cell.
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    # Reserve space for codes and long labels that cannot wrap at a word boundary.
    headers = tuple(c.text for c in table.rows[0].cells)
    layouts = {
        ("N°", "Choix", "Situation actuelle"): (1.0, 4.9, 3.2, 5.3, 2.0),
        ("N°", "Émetteur", "Récepteur"): (1.1, 3.0, 3.0, 4.6, 1.8, 2.9),
        ("N°", "Constat", "Cause"): (1.1, 5.1, 5.1, 5.1),
        ("Phase", "Moment", "Poste"): (3.8, 3.3, 2.8, 3.0, 3.5),
        ("Code", "Règle", "Nature"): (1.3, 5.5, 2.0, 2.2, 5.4),
        ("Code", "Libellé", "Type"): (3.1, 3.0, 3.0, 2.4, 0.7, 1.2, 3.0),
        ("Colonne", "Type", "PK"): (3.8, 2.7, 0.9, 3.7, 1.3, 4.0),
        ("Opération", "Synchronisation", "Actions"): (3.3, 2.9, 5.1, 2.8, 2.3),
        ("Chapitre", "Livrable", "Contenu"): (7.0, 2.0, 7.4),
        ("Acteur", "Nature", "Rôle"): (5.0, 2.4, 9.0),
    }
    sizes = layouts.get(headers[:3])
    if sizes and len(sizes) == len(table.columns):
        for column, size in zip(table.columns, sizes, strict=True):
            column.width = Cm(size)
    props = table._tbl.tblPr
    width = props.find(qn("w:tblW"))
    width.set(qn("w:type"), "pct")
    width.set(qn("w:w"), "4950")
    padding = OxmlElement("w:tblCellMar")
    for side in ("left", "right"):
        margin = OxmlElement("w:" + side)
        margin.set(qn("w:type"), "dxa")
        margin.set(qn("w:w"), "28" if len(table.columns) > 10 else "88")
        padding.append(margin)
    props.append(padding)
    for row in table.rows:
        tr = row._tr.get_or_add_trPr()
        if tr.find(qn("w:cantSplit")) is None:
            tr.insert(0, OxmlElement("w:cantSplit"))


def finish(docx_path: Path, *, course: str) -> None:
    doc = Document(str(docx_path))

    for section in doc.sections:
        section.page_height, section.page_width = Cm(29.7), Cm(21.0)
        section.left_margin = section.right_margin = Cm(2.23)
        section.top_margin = Cm(2.05)
        section.bottom_margin = Cm(2.35)

    styles = doc.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(10.5)
    styles["Normal"].font.color.rgb = INK
    for style in styles:
        if style.name.startswith("Heading") or style.name in ("TOC Heading", "Hyperlink"):
            style.font.color.rgb = ACCENT
    for level in range(1, 4):
        name = f"Heading {level}"
        if name in [s.name for s in styles]:
            heading = styles[name]
            _font(heading, "Georgia", (19, 13, 11)[level - 1], ACCENT if level == 1 else INK)
            heading.font.bold = level == 2
    if "TOC Heading" in styles:
        _font(styles["TOC Heading"], "Georgia", 18, ACCENT)

    _paginate(doc)
    for table in doc.tables:
        _fit_table(table)
        _set_borders(table)
        _shade_header(table)
        compact = table.cell(0, 0).text in {"N°", "Besoin", "Opération", "Phase", "Code"}
        size = 8 if len(table.columns) > 10 else (8.5 if compact else 9)
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if compact:
                        paragraph.paragraph_format.space_before = Pt(1)
                        paragraph.paragraph_format.space_after = Pt(1)
                    for run in paragraph.runs:
                        run.font.size = Pt(size)

    if _first(doc, "Title") is not None:
        _folio(doc)
    _cover(doc, course)
    _update_fields_on_open(doc)
    doc.core_properties.language = "fr-FR"
    doc.save(str(docx_path))


def _first(doc: object, style: str) -> Any:
    paragraphs = doc.paragraphs  # type: ignore[attr-defined]
    return next((p for p in paragraphs if p.style is not None and p.style.name == style), None)


def _font(obj: Any, family: str, size: float, color: RGBColor) -> None:
    obj.font.name = family
    obj.font.size = Pt(size)
    obj.font.color.rgb = color
    fonts = obj.element.get_or_add_rPr().rFonts
    for key in ("asciiTheme", "hAnsiTheme"):
        fonts.attrib.pop(qn("w:" + key), None)


def _rule(paragraph: Any, side: str) -> None:
    paragraph.paragraph_format.left_indent = Pt(1)
    paragraph.paragraph_format.right_indent = Pt(1)
    borders = OxmlElement("w:pBdr")
    line = OxmlElement("w:" + side)
    for key, value in (("val", "single"), ("sz", "6"), ("space", "7"), ("color", str(ACCENT))):
        line.set(qn("w:" + key), value)
    borders.append(line)
    paragraph._p.get_or_add_pPr().append(borders)


def _folio(doc: Any) -> None:
    section = doc.sections[0]
    section.different_first_page_header_footer = True
    section.footer_distance = Cm(1)
    p = section.footer.paragraphs[0]
    p.style = doc.styles["Normal"]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(16.4), WD_TAB_ALIGNMENT.RIGHT)
    _rule(p, "top")
    _font(p.add_run(doc.core_properties.title + "\t"), "Georgia", 9, INK)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    p._p.append(field)


def _cover(doc: Any, course: str) -> None:
    title, subtitle = _first(doc, "Title"), _first(doc, "Subtitle")
    author, date = _first(doc, "Author"), _first(doc, "Date")
    if title is None or date is None:
        return
    project, _, study = title.text.partition(" — ")
    if study:
        heading = title.insert_paragraph_before(study.upper())
        heading.paragraph_format.space_before = Cm(3)
        _font(heading.runs[0], "Calibri", 13, ACCENT)
        heading.runs[0].bold = True
        _rule(heading, "bottom")
        title.text = project
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.paragraph_format.left_indent = Pt(1)
    title.paragraph_format.space_before = Cm(1.4)
    title.paragraph_format.space_after = Pt(10)
    for run in title.runs:
        _font(run, "Georgia", 48, INK)
        run.bold = False
    if subtitle is not None:
        subtitle.alignment = WD_ALIGN_PARAGRAPH.LEFT
        subtitle.paragraph_format.right_indent = Cm(4)
        subtitle.paragraph_format.space_after = Cm(3)
        for run in subtitle.runs:
            _font(run, "Georgia", 17, ACCENT)
            run.italic = False
    if author is not None:
        label = author.insert_paragraph_before("Réalisé par")
        label.paragraph_format.space_after = Pt(9)
        _font(label.runs[0], "Calibri", 12, ACCENT)
        label.runs[0].bold = True
        for p in doc.paragraphs:
            if p.style.name == "Author":
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(5)
                for run in p.runs:
                    _font(run, "Georgia", 13, INK)
    course_par = date.insert_paragraph_before(course)
    course_par.paragraph_format.space_before = Cm(3)
    _rule(course_par, "top")
    for p in (course_par, date):
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for run in p.runs:
            _font(run, "Calibri", 12, INK)
    _page_break_after(date)


def _update_fields_on_open(doc: object) -> None:
    """Ask Word to refresh fields (table of contents, page numbers) when the document is opened."""
    settings = doc.settings.element  # type: ignore[attr-defined]
    if settings.find(qn("w:updateFields")) is None:
        flag = OxmlElement("w:updateFields")
        flag.set(qn("w:val"), "true")
        settings.append(flag)
