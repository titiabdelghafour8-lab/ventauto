"""Readability metrics of rendered diagrams, used as a CI gate.

A diagram that validates can still be unreadable. Graphviz computes the final geometry
(``-Tjson0``); from it we measure what a reader suffers from:

* **font** — size of the 10 pt diagram text once the figure is fitted to the A4 text area
  (16.6 × 24 cm), allowing a quarter turn for wide figures (the report rotates them);
* **crossings** — pairs of lines that cross;
* **through** — lines passing over a box they do not connect;
* **overlaps** — boxes overlapping each other.

Thresholds live in ``model/qualite.yaml`` (defaults plus per-diagram exceptions, each justified).
"""

from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from itertools import combinations, pairwise
from pathlib import Path
from typing import Any

import yaml

PAGE_W, PAGE_H = 16.6 / 2.54 * 72, 24.0 / 2.54 * 72  # A4 text area, in points
BASE_FONT = 10.0
FRAME_NODES = {"domaine", "externes"}  # drawn boundaries, not boxes
MIN_GAP = 3.0  # points required between two boxes

Point = tuple[float, float]
Segment = tuple[Point, Point]
Box = tuple[float, float, float, float]  # x0, y0, x1, y1


@dataclass(frozen=True)
class Metrics:
    name: str
    width: float
    height: float
    font_pt: float
    rotated: bool
    crossings: int
    through: int
    overlaps: int
    details: tuple[str, ...] = ()


@dataclass(frozen=True)
class Thresholds:
    min_font_pt: float = 7.0
    max_crossings: int = 0
    max_through: int = 0
    max_overlaps: int = 0


def _orient(a: Point, b: Point, c: Point) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def segments_cross(s: Segment, t: Segment) -> bool:
    """Proper crossing (touching at an end or overlapping collinearly does not count)."""
    (p1, p2), (p3, p4) = s, t
    d1, d2 = _orient(p3, p4, p1), _orient(p3, p4, p2)
    d3, d4 = _orient(p1, p2, p3), _orient(p1, p2, p4)
    return d1 * d2 < 0 and d3 * d4 < 0


def crossing_point(s: Segment, t: Segment) -> Point | None:
    """Point where two segments properly cross, if they do."""
    if not segments_cross(s, t):
        return None
    (x1, y1), (x2, y2) = s
    (x3, y3), (x4, y4) = t
    denominator = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    a = x1 * y2 - y1 * x2
    b = x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / denominator, (a * (y3 - y4) - (y1 - y2) * b) / denominator)


def _inside(point: Point, box: Box, margin: float) -> bool:
    return box[0] - margin <= point[0] <= box[2] + margin and box[1] - margin <= point[1] <= box[3] + margin


def segment_hits_box(s: Segment, box: Box, shrink: float = 2.0) -> bool:
    """Whether a segment passes through a box (shrunk a little to ignore grazing)."""
    x0, y0, x1, y1 = box[0] + shrink, box[1] + shrink, box[2] - shrink, box[3] - shrink
    if x0 >= x1 or y0 >= y1:
        return False
    (ax, ay), (bx, by) = s
    if all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in s):
        return True
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    edges = list(zip(corners, corners[1:] + corners[:1], strict=True))
    inside = any(x0 < x < x1 and y0 < y < y1 for x, y in ((ax, ay), (bx, by)))
    return inside or any(segments_cross(s, e) for e in edges)


def boxes_overlap(a: Box, b: Box, tolerance: float = 1.0) -> bool:
    return a[0] + tolerance < b[2] and b[0] + tolerance < a[2] and a[1] + tolerance < b[3] and b[1] + tolerance < a[3]


def _points(spline: str) -> list[Point]:
    out = []
    for token in spline.split():
        if token.startswith(("e,", "s,")):
            continue  # arrow tips, not part of the line
        x, y = token.split(",")[:2]
        out.append((float(x), float(y)))
    return out


def measure(name: str, layout_json: dict[str, Any]) -> Metrics:
    x0, y0, x1, y1 = (float(v) for v in layout_json["bb"].split(","))
    width, height = x1 - x0, y1 - y0
    upright = min(PAGE_W / width, PAGE_H / height, 1.0)
    turned = min(PAGE_W / height, PAGE_H / width, 1.0)
    scale, rotated = (turned, True) if turned > upright * 1.05 else (upright, False)

    boxes: dict[int, Box] = {}
    names: dict[int, str] = {o["_gvid"]: str(o.get("name", o["_gvid"])) for o in layout_json.get("objects", [])}
    for obj in layout_json.get("objects", []):
        if "pos" not in obj or obj.get("name") in FRAME_NODES or "nodes" in obj:
            continue
        cx, cy = (float(v) for v in obj["pos"].split(","))
        w, h = float(obj["width"]) * 72 / 2, float(obj["height"]) * 72 / 2
        boxes[obj["_gvid"]] = (cx - w, cy - h, cx + w, cy + h)

    edges: list[tuple[set[int], list[Segment]]] = []
    for edge in layout_json.get("edges", []):
        pts = _points(edge.get("pos", ""))
        ends = {edge["tail"], edge["head"]}
        edges.append((ends, list(pairwise(pts))))

    details: list[str] = []

    def label(ends: set[int]) -> str:
        return " — ".join(sorted(names.get(g, str(g)) for g in ends))

    crossings = 0
    for (ends_a, segs_a), (ends_b, segs_b) in combinations(edges, 2):
        shared = [boxes[g] for g in ends_a & ends_b if g in boxes]
        points = [p for s in segs_a for t in segs_b if (p := crossing_point(s, t)) is not None]
        # lines meeting at a shared box may touch next to it; a crossing anywhere else counts
        if any(not any(_inside(p, box, 12.0) for box in shared) for p in points):
            crossings += 1
            details.append(f"croisement : [{label(ends_a)}] × [{label(ends_b)}]")
    through = 0
    for ends, segs in edges:
        for gvid, box in boxes.items():
            if gvid not in ends and any(segment_hits_box(s, box) for s in segs):
                through += 1
                details.append(f"traversée : [{label(ends)}] sur {names.get(gvid)}")
    overlaps = 0
    for (ga, a), (gb, b) in combinations(boxes.items(), 2):
        # boxes must keep a small gap: font metrics differ slightly between platforms
        if boxes_overlap(a, b, tolerance=-MIN_GAP):
            overlaps += 1
            details.append(f"chevauchement : {names.get(ga)} / {names.get(gb)}")
    return Metrics(
        name, width, height, round(BASE_FONT * scale, 1), rotated, crossings, through, overlaps, tuple(details)
    )


def layout_of(dot_file: Path) -> dict[str, Any]:
    exe = shutil.which("dot")
    if exe is None:
        raise RuntimeError("Graphviz (`dot`) introuvable dans le PATH")
    out = subprocess.run([exe, "-Tjson0", str(dot_file)], check=True, capture_output=True, text=True)
    data: dict[str, Any] = json.loads(out.stdout)
    return data


def load_thresholds(path: Path | None) -> tuple[Thresholds, dict[str, Thresholds]]:
    if path is None or not path.exists():
        return Thresholds(), {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    defaults = Thresholds(**{k: v for k, v in (data.get("defaults") or {}).items() if k != "reason"})
    per: dict[str, Thresholds] = {}
    for name, spec in (data.get("diagrams") or {}).items():
        values = {**defaults.__dict__, **{k: v for k, v in spec.items() if k != "reason"}}
        per[name] = Thresholds(**values)
    return defaults, per


def violations(m: Metrics, t: Thresholds) -> list[str]:
    problems = []
    if m.font_pt < t.min_font_pt:
        problems.append(f"texte {m.font_pt} pt < {t.min_font_pt} pt")
    if m.crossings > t.max_crossings:
        problems.append(f"{m.crossings} croisement(s) > {t.max_crossings}")
    if m.through > t.max_through:
        problems.append(f"{m.through} ligne(s) traversant une boîte > {t.max_through}")
    if m.overlaps > t.max_overlaps:
        problems.append(f"{m.overlaps} chevauchement(s) > {t.max_overlaps}")
    return problems
