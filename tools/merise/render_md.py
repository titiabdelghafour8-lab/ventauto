"""Markdown documentation generated from the model (data dictionary, rules, flows)."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from .model import Attribute, FlowDiagram, Hypothesis, Mcd, Rule, RuleKind, Study

HEADER = "<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->\n\n"


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def table_md(headers: Sequence[str], rows: Iterable[Sequence[str]]) -> str:
    """Pipe table whose separator dashes are proportional to the column contents.

    Pandoc derives relative column widths from the separator line, so short code columns stay
    narrow and descriptive columns get the room (GitHub ignores the dash count).
    """
    body = [[_cell(c) for c in row] for row in rows]
    widths = [min(40, max(3, len(h), *(len(r[i]) for r in body if i < len(r)))) for i, h in enumerate(headers)]
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("-" * w for w in widths) + "|"]
    out += ["| " + " | ".join(row) + " |" for row in body]
    return "\n".join(out) + "\n"


def _refs(*groups: Iterable[str]) -> str:
    return ", ".join(code for group in groups for code in group)


def _attr_row(owner: str, a: Attribute) -> list[str]:
    return [
        f"`{a.code}`",
        a.label,
        a.type_label(),
        owner,
        "✔" if a.identifier else "",
        "" if a.optional else "✔",
        a.description,
    ]


def mcd_dictionary(mcd: Mcd) -> str:
    parts = [HEADER, f"# Dictionnaire des données — {mcd.name}\n\n"]
    if mcd.description:
        parts.append(mcd.description.strip() + "\n\n")

    parts.append(f"## Entités ({len(mcd.entities)})\n\n")
    parts.append(
        table_md(
            ["Entité", "Libellé", "Identifiant", "Description", "Règles / hypothèses"],
            [
                [
                    f"`{e.code}`",
                    e.label,
                    ", ".join(a.code for a in e.identifier) or f"hérité de `{mcd.parent_of(e.code)}`",
                    e.description,
                    _refs(e.rules, e.hypotheses),
                ]
                for e in mcd.entities
            ],
        )
    )

    parts.append(f"\n## Associations ({len(mcd.associations)})\n\n")
    parts.append(
        table_md(
            ["Association", "Libellé", "Rôles (cardinalités)", "Propriétés", "Règles / hypothèses"],
            [
                [
                    f"`{a.code}`",
                    a.label,
                    " ; ".join(f"{r.entity} ({r.card}{' R' if r.identifying else ''})" for r in a.roles),
                    ", ".join(x.code for x in a.attributes),
                    _refs(a.rules, a.hypotheses),
                ]
                for a in mcd.associations
            ],
        )
    )

    if mcd.specializations:
        parts.append("\n## Spécialisations\n\n")
        parts.append(
            table_md(
                ["Sur-type", "Sous-types", "Contrainte", "Règles"],
                [
                    [s.parent, ", ".join(s.children), s.kind.value or "aucune", _refs(s.rules)]
                    for s in mcd.specializations
                ],
            )
        )

    rows = [_attr_row(e.code, a) for e in mcd.entities for a in e.attributes]
    rows += [_attr_row(a.code, x) for a in mcd.associations for x in a.attributes]
    parts.append(f"\n## Propriétés ({len(rows)})\n\n")
    parts.append(table_md(["Code", "Libellé", "Type", "Porteur", "Id.", "Oblig.", "Remarque"], rows))

    if mcd.constraints:
        parts.append("\n## Contraintes d'intégrité\n\n")
        parts.append(
            table_md(
                ["Code", "Type", "Description", "Objets", "Règles"],
                [
                    [c.code, c.kind.value, c.description, ", ".join((*c.associations, *c.entities)), _refs(c.rules)]
                    for c in mcd.constraints
                ],
            )
        )

    if mcd.calculated:
        parts.append("\n## Données calculées (non mémorisées)\n\n")
        parts.append(
            table_md(
                ["Code", "Libellé", "Règle de calcul", "Règles"],
                [[f"`{d.code}`", d.label, d.formula, _refs(d.rules)] for d in mcd.calculated],
            )
        )
    return "".join(parts)


_KIND_LABEL = {
    RuleKind.DATA: "Données",
    RuleKind.PROCESSING: "Traitements",
    RuleKind.ORGANISATION: "Organisation",
}


def rules_markdown(rules: Sequence[Rule], study: Study | None = None) -> str:
    users: dict[str, list[str]] = {}
    if study is not None:
        for view, mcd in study.mcds.items():
            for element, code in mcd.rule_references():
                users.setdefault(code, []).append(f"{view}:{element}")
    return (
        HEADER
        + "# Règles de gestion\n\n"
        + table_md(
            ["Code", "Règle", "Nature", "Source", "Prise en compte"],
            [[r.code, r.text, _KIND_LABEL[r.kind], r.source, ", ".join(users.get(r.code, []))] for r in rules],
        )
    )


def hypotheses_markdown(hypotheses: Sequence[Hypothesis]) -> str:
    return (
        HEADER
        + "# Hypothèses complémentaires\n\n"
        + table_md(
            ["Code", "Hypothèse", "Justification"],
            [[h.code, h.text, h.justification] for h in hypotheses],
        )
    )


def flows_markdown(d: FlowDiagram) -> str:
    actors = {a.code: a for a in d.actors}

    def name(code: str) -> str:
        return actors[code].label if code in actors else code

    parts = [HEADER, f"# {d.name}\n\n"]
    if d.description:
        parts.append(d.description.strip() + "\n\n")
    parts.append("## Acteurs\n\n")
    parts.append(
        table_md(
            ["Acteur", "Nature", "Rôle"],
            [[a.label, a.kind.value, a.description] for a in d.actors],
        )
    )
    parts.append("\n## Flux\n\n")
    parts.append(
        table_md(
            ["N°", "Émetteur", "Récepteur", "Flux", "Support", "Fréquence"],
            [
                [str(f.num), name(f.source), name(f.target), f.label, f.document, f.frequency]
                for f in sorted(d.flows, key=lambda flow: flow.num)
            ],
        )
    )
    return "".join(parts)
