"""Graphviz (DOT) sources for MERISE diagrams.

Output is deterministic (model order, no timestamps) so that generated files can
be committed and compared in CI. Images are produced from these sources by the
``dot``/``neato`` executables, see :mod:`merise.cli`.
"""

from __future__ import annotations

from html import escape

from .model import ActorKind, Association, ConstraintKind, Entity, FlowDiagram, Mcd, McdView

_FONT = "Arial"  # native on Windows; Liberation Sans (same metrics) on Linux CI
_ENTITY_HEADER = "#dbe7f5"
_ASSOC_FILL = "#fdf3d8"
_EXTERNAL_FILL = "#eeeeee"
_CONSTRAINT = "#8a8a8a"  # constraints stay readable without competing with the structure


def _q(*lines: str) -> str:
    """Quote a DOT string literal; several arguments become centred lines."""
    escaped = (line.replace("\\", "\\\\").replace('"', '\\"') for line in lines)
    return '"' + "\\n".join(escaped) + '"'


def _node_id(prefix: str, code: str) -> str:
    return _q(f"{prefix}:{code}")


def _entity_label(e: Entity) -> str:
    rows = [
        f'<TR><TD BGCOLOR="{_ENTITY_HEADER}"><B>{escape(e.code)}</B></TD></TR>',
    ]
    body: list[str] = []
    for attr in e.attributes:
        name = escape(attr.code)
        body.append(f"<U>{name}</U>" if attr.identifier else name)
    rows.append('<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + ("<BR/>".join(body) or " ") + "</TD></TR>")
    return '<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4">' + "".join(rows) + "</TABLE>>"


def _association_label(a: Association) -> str:
    parts = [f"<B>{escape(a.code)}</B>"]
    parts += [escape(attr.code) for attr in a.attributes]
    return "<" + "<BR/>".join(parts) + ">"


def mcd_to_dot(mcd: Mcd, view: McdView | None = None) -> str:
    """Whole MCD, or one view: its entities plus, greyed, the entities its associations reach.

    Inter-association constraints are drawn on the whole MCD only, where all their associations appear.
    With a layout in the model, the author's placement is used instead (see ``render_layout``).
    """
    if mcd.layout is not None:
        from .render_layout import pinned_mcd_to_dot

        return pinned_mcd_to_dot(mcd, mcd.layout, view)
    shown = set(view.entities) if view else {e.code for e in mcd.entities}
    associations = view.scope(mcd)[1] if view else list(mcd.associations)
    reached = set(view.context) if view else set()
    title = f"{mcd.name} — {view.label}" if view else mcd.name

    lines = [
        f"// {title} — généré par merise, ne pas modifier à la main",
        "graph MCD {",
        '  layout=neato; overlap=vpsc; sep="+6"; splines=true; esep="+3"; mode=major;',
        f'  graph [fontname="{_FONT}", label={_q(title)}, labelloc=t, fontsize=18, pad=0.4];',
        f'  node [fontname="{_FONT}", fontsize=10];',
        f'  edge [fontname="{_FONT}", fontsize=10, len=0.55];',
    ]
    for e in mcd.entities:
        if e.code in shown:
            lines.append(f"  {_node_id('E', e.code)} [shape=plaintext, label={_entity_label(e)}];")
        elif e.code in reached:
            lines.append(
                f'  {_node_id("E", e.code)} [shape=box, style=dashed, color="{_CONSTRAINT}", '
                f'fontcolor="{_CONSTRAINT}", label={_q(e.code)}];'
            )
    for a in associations:
        lines.append(
            f'  {_node_id("A", a.code)} [shape=ellipse, style=filled, fillcolor="{_ASSOC_FILL}", '
            f"label={_association_label(a)}];"
        )
        for i, role in enumerate(a.roles):
            card = f"{role.card}{' (R)' if role.identifying else ''}"
            label = _q(card, role.label) if role.label else _q(card)
            lines.append(
                f"  {_node_id('A', a.code)} -- {_node_id('E', role.entity)} [label={label}, id={_q(f'{a.code}.{i}')}];"
            )
    for s in mcd.specializations:
        if s.parent not in shown:
            continue
        spec = _node_id("S", s.parent)
        lines.append(f"  {spec} [shape=triangle, label={_q(s.kind.value or ' ')}, width=0.5, height=0.45];")
        lines.append(f"  {spec} -- {_node_id('E', s.parent)} [dir=forward, arrowhead=normal];")
        for child in s.children:
            lines.append(f"  {_node_id('E', child)} -- {spec};")
    for c in mcd.constraints:
        if view is not None or c.kind is ConstraintKind.VALUE or not c.associations:
            continue  # views show structure only; value constraints are documented, not drawn
        node = _node_id("C", c.code)
        lines.append(
            f"  {node} [shape=circle, label={_q(c.kind.value)}, width=0.4, fixedsize=true, "
            f'fontsize=8, color="{_CONSTRAINT}", fontcolor="{_CONSTRAINT}"];'
        )
        for code in c.associations:
            lines.append(
                f'  {node} -- {_node_id("A", code)} [style=dashed, color="{_CONSTRAINT}", penwidth=0.6, len=0.5];'
            )
    lines.append("}")
    return "\n".join(lines) + "\n"


def flows_to_dot(d: FlowDiagram) -> str:
    if d.layout is not None:
        from .render_layout import pinned_flows_to_dot

        return pinned_flows_to_dot(d, d.layout)
    lines = [
        f"// {d.name} — généré par merise, ne pas modifier à la main",
        "digraph FLUX {",
        "  rankdir=LR; nodesep=0.6; ranksep=1.4; splines=true;",
        f'  graph [fontname="{_FONT}", label={_q(d.name)}, labelloc=t, fontsize=18, pad=0.4];',
        f'  node [fontname="{_FONT}", fontsize=11, shape=ellipse];',
        f'  edge [fontname="{_FONT}", fontsize=10];',
        "  subgraph cluster_domain {",
        f'    label={_q(d.domain)}; style=rounded; color="#335c99"; penwidth=2;',
    ]
    for a in d.actors:
        if a.kind is ActorKind.INTERNAL:
            lines.append(f"    {_node_id('X', a.code)} [label={_q(a.label)}];")
    lines.append("  }")
    for a in d.actors:
        if a.kind is ActorKind.EXTERNAL:
            lines.append(
                f'  {_node_id("X", a.code)} [label={_q(a.label)}, style="filled,dashed", fillcolor="{_EXTERNAL_FILL}"];'
            )
    for f in sorted(d.flows, key=lambda flow: flow.num):
        lines.append(
            f"  {_node_id('X', f.source)} -> {_node_id('X', f.target)} [label={_q(str(f.num))}, tooltip={_q(f.label)}];"
        )
    lines.append("}")
    return "\n".join(lines) + "\n"
