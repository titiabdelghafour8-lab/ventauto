"""Markdown for the logical model (L8 / L14) and the storage estimate (L9)."""

from __future__ import annotations

from .mld import Mld, Table
from .render_md import HEADER, table_md
from .volumes import Estimate, human_bytes


def _column_label(table: Table, name: str) -> str:
    fk = any(name in fk.columns for fk in table.foreign_keys)
    label = f"#{name}" if fk else name
    return f"**{label}**" if name in table.primary_key else label


def schema_line(table: Table) -> str:
    """Classic textual notation: TABLE (**pk**, column, #foreign_key)."""
    return f"**{table.name}** (" + ", ".join(_column_label(table, c.name) for c in table.columns) + ")"


def mld_markdown(mld: Mld) -> str:
    parts = [HEADER, f"# {mld.name}\n\n"]
    parts.append(
        "Notation : clé primaire en **gras**, clé étrangère préfixée par `#`. "
        f"{len(mld.tables)} tables dérivées du MCD par les règles de passage R1 à R5.\n\n"
    )
    parts.append("## Schéma relationnel\n\n")
    parts += [f"- {schema_line(t)}\n" for t in mld.tables]

    parts.append("\n## Description des tables\n")
    for t in mld.tables:
        parts.append(f"\n### {t.name}\n\n_Origine : {t.origin}._\n\n")
        rows = []
        for c in t.columns:
            fk = next((f for f in t.foreign_keys if c.name in f.columns), None)
            ref = ""
            if fk is not None:
                ref = f"{fk.table}.{fk.ref_columns[fk.columns.index(c.name)]}"
            rows.append(
                [
                    f"`{c.name}`",
                    c.type_label,
                    "✔" if c.name in t.primary_key else "",
                    ref,
                    "" if c.nullable else "✔",
                    c.source,
                ]
            )
        parts.append(table_md(["Colonne", "Type", "PK", "FK →", "Oblig.", "Origine"], rows))
        for unique in t.unique:
            parts.append(f"\nUnicité : ({', '.join(unique)}).\n")
    return "".join(parts)


def volumes_markdown(estimate: Estimate, *, title: str) -> str:
    rows = [
        [
            t.table,
            str(t.row_size),
            f"{t.occurrences:,}".replace(",", " "),
            human_bytes(t.volume),
            t.basis,
        ]
        for t in sorted(estimate.tables, key=lambda t: -t.volume)
    ]
    parts = [HEADER, f"# {title}\n\n"]
    parts.append(
        f"Horizon : **{estimate.horizon_years} ans** (stock initial + croissance annuelle × horizon). "
        "Taille de ligne : somme des tailles logiques des colonnes (texte : longueur maximale ; nombre : "
        "chiffres compactés ; date : 7 octets).\n\n"
    )
    parts.append(table_md(["Table", "Ligne (o)", "Occurrences", "Volume", "Base de l'estimation"], rows))
    parts.append(
        f"\n| Synthèse | Valeur |\n|---|---|\n| Occurrences totales | {estimate.occurrences:,} |\n".replace(",", " ")
        + f"| Volume des données | {human_bytes(estimate.data_volume)} |\n"
        f"| Index et espace libre (+{round(estimate.index_overhead * 100)} %) | "
        f"{human_bytes(estimate.total_volume - estimate.data_volume)} |\n"
        f"| **Volume total à prévoir** | **{human_bytes(estimate.total_volume)}** |\n"
    )
    return "".join(parts)
