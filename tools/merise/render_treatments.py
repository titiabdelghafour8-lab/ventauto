"""Diagrams and documents for the process models (L10, L11) and the data-process validation (L12)."""

from __future__ import annotations

import textwrap
from html import escape

from .model import Mcd, RuleKind, Study
from .render_dot import _FONT, _node_id, _q
from .render_md import HEADER, table_md
from .treatments import CRUD, EventKind, Mct, Mot, Operation, Process, validate_mct, validate_mot
from .validate import Severity

_EVENT_STYLE = {
    EventKind.EXTERNAL: 'shape=ellipse, style=filled, fillcolor="#eeeeee"',
    EventKind.TEMPORAL: 'shape=ellipse, style="filled,dashed", fillcolor="#fdf3d8"',
    EventKind.INTERNAL: "shape=ellipse",
    EventKind.RESULT: 'shape=box, style="rounded,filled", fillcolor="#dbe7f5"',
}
ACTION_WIDTH = 42  # characters per line inside an operation box, keeps diagrams printable
_NATURE_FILL = {"manuel": "#ffffff", "conversationnel": "#fdf3d8", "automatique": "#dbe7f5"}


def _operation_label(op: Operation) -> str:
    sync = f"{op.logic.value} ({', '.join(op.sync)})" if len(op.sync) > 1 else op.sync[0]
    if op.condition:
        sync += f" — {op.condition}"
    lines = []
    for action in op.actions:
        wrapped = textwrap.wrap(action, ACTION_WIDTH) or [action]
        lines.append("• " + escape(wrapped[0]))
        lines += ["   " + escape(rest) for rest in wrapped[1:]]
    actions = "<BR ALIGN='LEFT'/>".join(lines)
    rows = [
        f'<TR><TD BGCOLOR="#eeeeee"><FONT POINT-SIZE="9">{escape(sync)}</FONT></TD></TR>',
        f'<TR><TD BGCOLOR="#dbe7f5"><B>{escape(op.code)} — {escape(op.label)}</B></TD></TR>',
    ]
    if actions:
        rows.append(f'<TR><TD ALIGN="LEFT"><FONT POINT-SIZE="9">{actions}<BR ALIGN="LEFT"/></FONT></TD></TR>')
    return '<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4">' + "".join(rows) + "</TABLE>>"


def mct_to_dot(mct: Mct, process: Process) -> str:
    events = {e.code: e for e in mct.events}
    used = [c for op in process.operations for c in (*op.sync, *(r.event for r in op.results))]
    lines = [
        f"// {mct.name} — {process.label} — généré par merise, ne pas modifier à la main",
        "digraph MCT {",
        "  rankdir=TB; nodesep=0.25; ranksep=0.45;",
        f'  graph [fontname="{_FONT}", label={_q(f"{mct.name} — {process.code} {process.label}")}, '
        "labelloc=t, fontsize=16, pad=0.3];",
        f'  node [fontname="{_FONT}", fontsize=10];',
        f'  edge [fontname="{_FONT}", fontsize=9];',
    ]
    for code in dict.fromkeys(used):
        event = events.get(code)
        if event is not None:
            lines.append(f"  {_node_id('V', code)} [{_EVENT_STYLE[event.kind]}, label={_q(code, event.label)}];")
    for op in process.operations:
        lines.append(f"  {_node_id('O', op.code)} [shape=plaintext, label={_operation_label(op)}];")
        lines += [f"  {_node_id('V', c)} -> {_node_id('O', op.code)};" for c in op.sync if c in events]
        for r in op.results:
            if r.event in events:
                label = "" if r.when == "toujours" else f", label={_q(r.when)}"
                lines.append(f"  {_node_id('O', op.code)} -> {_node_id('V', r.event)} [style=bold{label}];")
    lines.append("}")
    return "\n".join(lines) + "\n"


def mct_markdown(mct: Mct) -> str:
    parts = [HEADER, f"# {mct.name}\n\n## Événements et résultats\n\n"]
    parts.append(
        table_md(["Code", "Événement / résultat", "Nature"], [[e.code, e.label, e.kind.value] for e in mct.events])
    )
    for p in mct.processes:
        parts.append(f"\n## {p.code} — {p.label}\n\n")
        rows = []
        for op in p.operations:
            sync = f" {op.logic.value} ".join(op.sync) + (f" ({op.condition})" if op.condition else "")
            results = " ; ".join(r.event + ("" if r.when == "toujours" else f" si {r.when}") for r in op.results)
            rows.append([f"**{op.code}** {op.label}", sync, " ; ".join(op.actions), results, ", ".join(op.rules)])
        parts.append(
            table_md(["Opération", "Synchronisation", "Actions", "Règles d'émission", "Règles de gestion"], rows)
        )
    return "".join(parts)


def mot_to_dot(mot: Mot) -> str:
    lines = [
        f"// {mot.name} — généré par merise, ne pas modifier à la main",
        "digraph MOT {",
        "  rankdir=TB; nodesep=0.5; ranksep=0.5; newrank=true;",
        f'  graph [fontname="{_FONT}", label={_q(mot.name)}, labelloc=t, fontsize=16, pad=0.3];',
        f'  node [fontname="{_FONT}", fontsize=10, shape=box, style="rounded,filled"];',
        f'  edge [fontname="{_FONT}", fontsize=9];',
    ]
    for post in mot.posts:
        lines.append(f"  subgraph cluster_{post.code} {{")
        lines.append(f'    label={_q(post.label)}; style=rounded; color="#335c99";')
        for ph in mot.phases:
            if ph.post == post.code:
                label = _q(f"{ph.code} — {ph.label}", f"{ph.nature.value} · {ph.moment}")
                lines.append(
                    f'    {_node_id("P", ph.code)} [label={label}, fillcolor="{_NATURE_FILL[ph.nature.value]}"];'
                )
        lines.append("  }")
    for before, after in zip(mot.phases, mot.phases[1:], strict=False):
        lines.append(f"  {_node_id('P', before.code)} -> {_node_id('P', after.code)};")
    for ph in mot.phases:
        for loop in ph.returns:
            back = f"{_node_id('P', ph.code)} -> {_node_id('P', loop.event)}"
            lines.append(f"  {back} [style=dashed, label={_q(loop.when)}];")
    lines.append("}")
    return "\n".join(lines) + "\n"


def mot_markdown(mot: Mot, mct: Mct) -> str:
    posts = {p.code: p.label for p in mot.posts}
    ops = {op.code: op for op in mct.operations}
    parts = [HEADER, f"# {mot.name}\n\n"]
    parts.append(f"Procédure organisant le processus **{mot.process}** du MCT.\n\n")
    parts.append(
        table_md(
            ["Phase", "Moment", "Poste", "Nature", "Opération(s) du MCT"],
            [
                [
                    f"**{ph.code}** {ph.label}",
                    ph.moment,
                    posts.get(ph.post, ph.post),
                    ph.nature.value,
                    ", ".join(f"{c} {ops[c].label}" if c in ops else c for c in ph.operations),
                ]
                for ph in mot.phases
            ],
        )
    )
    parts.append("\n## Description des phases\n")
    for ph in mot.phases:
        parts.append(f"\n### {ph.code} — {ph.label}\n\n")
        parts.append(
            f"- **Poste** : {posts.get(ph.post, ph.post)} · **Nature** : {ph.nature.value} · **Moment** : {ph.moment}\n"
        )
        parts.append(f"- **Entrées** : {' ; '.join(ph.inputs) or '—'}\n")
        parts.append(f"- **Sorties** : {' ; '.join(ph.outputs) or '—'}\n")
        parts += [f"  1. {t}\n" if i == 0 else f"  {i + 1}. {t}\n" for i, t in enumerate(ph.tasks)]
    return "".join(parts)


def validation_markdown(study: Study, mcd: Mcd, mct: Mct, mot: Mot | None) -> str:
    ops = mct.operations
    objects = [e.code for e in mcd.entities] + [
        a.code
        for a in mcd.associations
        if a.attributes or a.arity > 2 or all(not r.card.is_functional for r in a.roles)
    ]
    access = {(target, op.code): letters for op in ops for target, letters in op.data}
    parts = [HEADER, "# Validation données-traitements\n\n"]
    parts.append(
        "Matrice des accès des opérations du MCT aux objets du MCD futur (C créer, R lire, U modifier, "
        "D supprimer). Une ligne sans **C** signale un objet que rien ne crée ; une colonne vide, une "
        "opération sans donnée.\n\n"
    )
    rows = []
    for obj in objects:
        cells = [access.get((obj, op.code), "") for op in ops]
        created = any("C" in c for c in cells)
        rows.append([f"`{obj}`", *cells, "✔" if created else "✘"])
    parts.append(table_md(["Objet", *[op.code for op in ops], "Créé"], rows))

    issues = list(validate_mct(mct, mcd, study)) + (list(validate_mot(mot, mct)) if mot else [])
    processing = [r for r in study.rules if r.kind is RuleKind.PROCESSING]
    handled = {r for op in ops for r in op.rules}
    realised = {c for ph in (mot.phases if mot else ()) for c in ph.operations}
    process_ops = next((p.operations for p in mct.processes if mot and p.code == mot.process), ())
    checks = [
        (
            "Chaque entité du MCD est créée par une opération",
            all(any("C" in access.get((e.code, op.code), "") for op in ops) for e in mcd.entities),
        ),
        ("Chaque opération n'accède qu'à des objets du MCD", not any(i.code == "MCT006" for i in issues)),
        (
            f"Chaque règle de traitement est prise en compte ({len(processing)} règles)",
            all(r.code in handled for r in processing),
        ),
        ("Chaque événement interne est produit et utilisé", not any(i.code in {"MCT003", "MCT004"} for i in issues)),
        (
            "Chaque opération de la procédure VENTE est réalisée par une phase du MOT",
            bool(process_ops) and all(op.code in realised for op in process_ops),
        ),
        ("Aucune erreur de cohérence MCD / MCT / MOT", not any(i.severity is Severity.ERROR for i in issues)),
    ]
    parts.append("\n## Contrôles\n\n")
    parts.append(table_md(["Contrôle", "Résultat"], [[label, "✔" if ok else "✘"] for label, ok in checks]))
    parts.append(f"\nLettres utilisées : {', '.join(CRUD)}.\n")
    return "".join(parts)
