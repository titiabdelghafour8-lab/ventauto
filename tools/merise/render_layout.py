"""Rendering of diagrams whose layout is decided by the author (``layout`` in the model).

Automatic force-directed layout gives "spaghetti" beyond a handful of entities. Like MERISE
design tools, the author places entities (or actors) on a grid; everything else is derived:

* an association sits between the entities it links (several associations between the same
  pair are spread side by side), an n-ary association at their centre;
* lines are straight and drawn under the boxes; cardinalities sit next to the entity;
* inter-association constraints are not drawn: they cross everything; the dictionary lists them;
* in a flow diagram, the flows of one direction between two actors share one arrow labelled
  with their numbers, and opposite directions use opposite sides of the actors.
"""

from __future__ import annotations

import textwrap
from collections import defaultdict
from math import hypot

from .model import ActorKind, FlowDiagram, Layout, Mcd, McdView
from .render_dot import _ASSOC_FILL, _CONSTRAINT, _EXTERNAL_FILL, _FONT, _association_label, _entity_label, _node_id, _q

Point = tuple[float, float]
GAP_ACROSS = 2.4  # inches between parallel associations placed side by side (ellipses are wide)
GAP_ALONG = 0.75  # inches between parallel associations stacked vertically


def _pos(point: Point, scale: float) -> str:
    """Graphviz position in inches, pinned; the grid's y axis points down, Graphviz's up."""
    return f'pos="{point[0] * scale:.3f},{-point[1] * scale:.3f}!"'


def _centre(points: list[Point]) -> Point:
    return (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))


def association_positions(mcd: Mcd, layout: Layout) -> dict[str, Point]:
    """Explicit positions win; otherwise midpoint / centroid, parallel associations spread apart."""
    by_pair: dict[frozenset[str], list[str]] = defaultdict(list)
    for a in mcd.associations:
        if a.arity == 2:
            by_pair[frozenset(r.entity for r in a.roles)].append(a.code)
    placed: dict[str, Point] = {}
    for a in mcd.associations:
        explicit = layout.at(a.code)
        ends = [layout.at(r.entity) for r in a.roles]
        if explicit is not None:
            placed[a.code] = explicit
            continue
        if any(p is None for p in ends):
            continue
        points = [p for p in ends if p is not None]
        centre = _centre(points)
        if a.arity == 2:
            siblings = by_pair[frozenset(r.entity for r in a.roles)]
            if len(siblings) > 1:
                (x1, y1), (x2, y2) = points
                length = hypot(x2 - x1, y2 - y1) or 1.0
                nx, ny = -(y2 - y1) / length, (x2 - x1) / length  # unit normal
                k = siblings.index(a.code) - (len(siblings) - 1) / 2
                gap = (abs(nx) * GAP_ACROSS + abs(ny) * GAP_ALONG) / layout.scale
                centre = (centre[0] + nx * k * gap, centre[1] + ny * k * gap)
        placed[a.code] = centre
    return placed


def pinned_mcd_to_dot(mcd: Mcd, layout: Layout, view: McdView | None = None) -> str:
    if view is not None and view.positions:
        layout = Layout({**layout.positions, **view.positions}, layout.scale)
    shown = set(view.entities) if view else {e.code for e in mcd.entities}
    associations = view.scope(mcd)[1] if view else list(mcd.associations)
    reached = set(view.context) if view else set()
    title = f"{mcd.name} — {view.label}" if view else mcd.name
    assoc_pos = association_positions(mcd, layout)
    s = layout.scale

    lines = [
        f"// {title} — généré par merise (plan fixé par l'auteur), ne pas modifier à la main",
        "graph MCD {",
        "  layout=neato; splines=false; overlap=true; outputorder=edgesfirst;",
        f'  graph [fontname="{_FONT}", label={_q(title)}, labelloc=t, fontsize=18, pad=0.3];',
        f'  node [fontname="{_FONT}", fontsize=10];',
        f'  edge [fontname="{_FONT}", fontsize=10, labeldistance=1.8, labelangle=25];',
    ]
    for e in mcd.entities:
        point = layout.at(e.code)
        if point is None:
            continue
        if e.code in shown:
            lines.append(f"  {_node_id('E', e.code)} [shape=plaintext, {_pos(point, s)}, label={_entity_label(e)}];")
        elif e.code in reached:
            lines.append(
                f'  {_node_id("E", e.code)} [shape=box, style="dashed,filled", fillcolor=white, '
                f'color="{_CONSTRAINT}", fontcolor="{_CONSTRAINT}", {_pos(point, s)}, label={_q(e.code)}];'
            )
    for a in associations:
        if a.code not in assoc_pos:
            continue
        lines.append(
            f'  {_node_id("A", a.code)} [shape=ellipse, style=filled, fillcolor="{_ASSOC_FILL}", '
            f"{_pos(assoc_pos[a.code], s)}, label={_association_label(a)}];"
        )
        for i, role in enumerate(a.roles):
            card = f"{role.card}{' (R)' if role.identifying else ''}"
            # From a single-valued role towards the determined entity.
            arrow = ""
            if a.arity == 2:
                source = a.roles[1 - i].card
                if source.max == 1 and (role.card.max is None or source.min > role.card.min):
                    arrow = ", dir=forward, arrowsize=0.7"
            lines.append(
                f"  {_node_id('A', a.code)} -- {_node_id('E', role.entity)} "
                f"[headlabel={_q(card)}, id={_q(f'{a.code}.{i}')}{arrow}];"
            )
    for spec in mcd.specializations:
        parent = layout.at(spec.parent)
        children = [layout.at(c) for c in spec.children]
        if spec.parent not in shown or parent is None or any(c is None for c in children):
            continue
        middle = _centre([c for c in children if c is not None])
        point = (parent[0] + 0.55 * (middle[0] - parent[0]), parent[1] + 0.55 * (middle[1] - parent[1]))
        node = _node_id("S", spec.parent)
        lines.append(
            f"  {node} [shape=triangle, style=filled, fillcolor=white, {_pos(point, s)}, "
            f"label={_q(spec.kind.value or ' ')}, width=0.5, height=0.45];"
        )
        lines.append(f"  {node} -- {_node_id('E', spec.parent)} [dir=forward, arrowhead=normal];")
        lines += [f"  {_node_id('E', child)} -- {node};" for child in spec.children]
    lines.append("}")
    return "\n".join(lines) + "\n"


def _ports(src: str, dst: str, start: Point, end: Point, external: set[str]) -> str:
    """Ports separating the two directions between a pair of actors.

    Between two internal actors, each direction runs on its own side. With an external actor,
    only the internal end is split: the two arrows leave the internal actor on opposite sides and
    meet at the external one, so they never cross the other flows reaching it.
    """
    horizontal = abs(end[0] - start[0]) >= abs(end[1] - start[1])
    if src in external or dst in external:
        inner_is_src = dst in external
        inner, outer = (start, end) if inner_is_src else (end, start)
        if horizontal:
            side = "n" if inner_is_src else "s"
        else:
            vertical = "s" if outer[1] >= inner[1] else "n"  # grid y points down
            facing = "e" if outer[0] >= inner[0] else "w"
            away = {"e": "w", "w": "e"}[facing]
            side = vertical + (facing if inner_is_src else away)
        return f", tailport={side}" if inner_is_src else f", headport={side}"
    port = "n" if horizontal else "e"
    if src > dst:
        port = {"n": "s", "e": "w"}[port]
    return f", tailport={port}, headport={port}"


ACTOR_WIDTH = 22  # characters per line in an actor label
FRAME_MARGIN = 1.7  # grid units between a frame and the actors it encloses


def _frame(name: str, label: str, points: list[Point], scale: float, style: str, *, title: str = "t") -> list[str]:
    """A labelled frame around a group of actors, drawn behind them (empty list if no actor)."""
    if not points:
        return []
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    centre = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2 - 0.3)
    width = (max(xs) - min(xs) + 2 * FRAME_MARGIN) * scale
    height = (max(ys) - min(ys) + 2 * FRAME_MARGIN + 0.6) * scale
    return [
        f"  {_q(name)} [shape=box, {style}, label={_q(label)}, labelloc={title}, fontsize=12, "
        f"width={width:.3f}, height={height:.3f}, {_pos(centre, scale)}];"
    ]


def pinned_flows_to_dot(d: FlowDiagram, layout: Layout) -> str:
    s = layout.scale
    actors = {a.code: a for a in d.actors}
    lines = [
        f"// {d.name} — généré par merise (plan fixé par l'auteur), ne pas modifier à la main",
        "digraph FLUX {",
        "  layout=neato; splines=false; overlap=true; outputorder=edgesfirst;",
        f'  graph [fontname="{_FONT}", label={_q(d.name)}, labelloc=t, fontsize=18, pad=0.3];',
        f'  node [fontname="{_FONT}", fontsize=11, shape=ellipse, style=filled, fillcolor=white];',
        f'  edge [fontname="{_FONT}", fontsize=11, fontcolor="#335c99"];',
    ]
    lines += _frame(
        "domaine",
        f"Domaine étudié — {d.domain}",
        [p for a in d.actors if a.kind is ActorKind.INTERNAL and (p := layout.at(a.code)) is not None],
        s,
        'color="#335c99", penwidth=2, style="rounded"',
    )
    lines += _frame(
        "externes",
        "Acteurs externes (hors domaine)",
        [p for a in d.actors if a.kind is ActorKind.EXTERNAL and (p := layout.at(a.code)) is not None],
        s,
        'color="#8a8a8a", penwidth=1.2, style="rounded,dashed", fontcolor="#555555"',
        title="b",  # flows arrive from above: keep the title clear of them
    )
    for a in d.actors:
        point = layout.at(a.code)
        if point is None:
            continue
        style = (
            f'shape=box, style="filled,dashed", fillcolor="{_EXTERNAL_FILL}"' if a.kind is ActorKind.EXTERNAL else ""
        )
        extra = f", {style}" if style else ""
        label = _q(*textwrap.wrap(a.label, ACTOR_WIDTH)) if len(a.label) > ACTOR_WIDTH else _q(a.label)
        lines.append(f"  {_node_id('X', a.code)} [label={label}, {_pos(point, s)}{extra}];")

    grouped: dict[tuple[str, str], list[int]] = defaultdict(list)
    for f in sorted(d.flows, key=lambda flow: flow.num):
        grouped[(f.source, f.target)].append(f.num)
    for (src, dst), nums in grouped.items():
        start, end = layout.at(src), layout.at(dst)
        if src not in actors or dst not in actors or start is None or end is None:
            continue
        external = {a.code for a in d.actors if a.kind is ActorKind.EXTERNAL}
        ports = _ports(src, dst, start, end, external) if (dst, src) in grouped else ""
        label = ", ".join(map(str, nums))
        lines.append(f"  {_node_id('X', src)} -> {_node_id('X', dst)} [label={_q(label)}{ports}];")
    lines.append("}")
    return "\n".join(lines) + "\n"
