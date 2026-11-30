from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from merise import cli
from merise.loader import ModelError, load_study
from merise.model import Layout
from merise.quality import (
    Metrics,
    Thresholds,
    boxes_overlap,
    crossing_point,
    load_thresholds,
    measure,
    segment_hits_box,
    segments_cross,
    violations,
)
from merise.render_dot import flows_to_dot, mcd_to_dot
from merise.render_layout import association_positions
from merise.validate import validate_study

from .conftest import dump

# --- model and validation ------------------------------------------------------------------


@pytest.fixture
def laid_out(mcd_data: dict[str, Any]) -> dict[str, Any]:
    mcd_data["layout"] = {"scale": 0.5, "positions": {"CLIENT": [0, 0], "COMMANDE": [6, 0]}}
    return mcd_data


def test_layout_is_loaded(make_study: Callable[..., Path], laid_out: dict[str, Any]) -> None:
    layout = load_study(make_study(mcd=laid_out)).mcds["vue"].layout
    assert layout is not None
    assert layout.scale == 0.5
    assert layout.at("COMMANDE") == (6.0, 0.0)
    assert layout.at("ABSENT") is None


@pytest.mark.parametrize(
    ("layout", "message"),
    [
        ({"scale": 9, "positions": {}}, "'scale'"),
        ({"positions": ["CLIENT"]}, "'positions'"),
        ({"positions": {"CLIENT": [1]}}, r"\[x, y\]"),
        ({"positions": {"CLIENT": ["a", 1]}}, r"\[x, y\]"),
        ({"size": 1, "positions": {}}, "inconnue"),
    ],
)
def test_layout_errors(
    make_study: Callable[..., Path], mcd_data: dict[str, Any], layout: dict[str, Any], message: str
) -> None:
    mcd_data["layout"] = layout
    with pytest.raises(ModelError, match=message):
        load_study(make_study(mcd=mcd_data))


def test_layout_checks(make_study: Callable[..., Path], laid_out: dict[str, Any], flux_data: dict[str, Any]) -> None:
    laid_out["layout"]["positions"] = {"CLIENT": [0, 0], "GHOST": [1, 1], "PASSER": [0, 0]}
    flux_data["layout"] = {"positions": {"CLIENT": [0, 0]}}
    codes = sorted(i.code for i in validate_study(load_study(make_study(mcd=laid_out, flux=flux_data))))
    assert codes == ["LAY001", "LAY001", "LAY002", "LAY003"]


def test_view_positions_and_context_are_checked(make_study: Callable[..., Path], laid_out: dict[str, Any]) -> None:
    laid_out["views"] = [
        {"code": "v", "label": "V", "entities": ["CLIENT"], "context": ["GHOST"], "positions": {"NOPE": [1, 1]}},
        {"code": "w", "label": "W", "entities": ["COMMANDE"]},
    ]
    codes = sorted(i.code for i in validate_study(load_study(make_study(mcd=laid_out))))
    assert codes == ["LAY002", "MCD018"]


# --- pinned rendering ----------------------------------------------------------------------


def test_association_positions(make_study: Callable[..., Path], laid_out: dict[str, Any]) -> None:
    laid_out["associations"] += [
        {
            "code": "ANNULER",
            "label": "a",
            "roles": [{"entity": "CLIENT", "card": "0,n"}, {"entity": "COMMANDE", "card": "0,1"}],
        },
        {
            "code": "LIBRE",
            "label": "l",
            "roles": [{"entity": "CLIENT", "card": "0,n"}, {"entity": "COMMANDE", "card": "0,n"}],
        },
    ]
    laid_out["layout"]["positions"]["LIBRE"] = [3, 5]
    mcd = load_study(make_study(mcd=laid_out)).mcds["vue"]
    assert mcd.layout is not None
    placed = association_positions(mcd, mcd.layout)
    assert placed["LIBRE"] == (3.0, 5.0)  # explicit position wins
    (x1, y1), (x2, y2) = placed["PASSER"], placed["ANNULER"]
    assert x1 == x2 == 3.0  # siblings stay between their entities
    assert abs(y1 - y2) == pytest.approx(0.75 / 0.5)  # spread vertically on a horizontal pair


def test_association_without_positioned_entities_is_skipped(
    make_study: Callable[..., Path], mcd_data: dict[str, Any]
) -> None:
    mcd = load_study(make_study(mcd=mcd_data)).mcds["vue"]
    assert association_positions(mcd, Layout({"CLIENT": (0, 0)})) == {}


def test_pinned_mcd(make_study: Callable[..., Path], laid_out: dict[str, Any]) -> None:
    laid_out["entities"].append({"code": "VIP", "label": "v", "attributes": []})
    laid_out["entities"].append({"code": "PRO", "label": "p", "attributes": []})
    laid_out["specializations"] = [{"parent": "CLIENT", "children": ["VIP", "PRO"], "kind": "XT"}]
    laid_out["layout"]["positions"] |= {"VIP": [-3, 4], "PRO": [3, 4]}
    laid_out["views"] = [
        {
            "code": "v",
            "label": "Ventes",
            "entities": ["COMMANDE"],
            "context": ["CLIENT"],
            "positions": {"CLIENT": [0, 3]},
        }
    ]
    mcd = load_study(make_study(mcd=laid_out)).mcds["vue"]
    dot = mcd_to_dot(mcd)
    assert 'pos="0.000,-0.000!"' in dot
    assert 'pos="3.000,-0.000!"' in dot  # PASSER at the midpoint
    assert "splines=false" in dot
    assert '[headlabel="1,1"' in dot
    assert '"S:CLIENT" [shape=triangle' in dot
    view = mcd_to_dot(mcd, mcd.views[0])
    assert '"E:CLIENT" [shape=box, style="dashed,filled"' in view
    assert 'pos="0.000,-1.500!"' in view  # view override of the context entity
    assert "S:CLIENT" not in view


def test_pinned_flows(make_study: Callable[..., Path], flux_data: dict[str, Any]) -> None:
    flux_data["actors"] += [
        {"code": "CHEF", "label": "Chef", "kind": "interne"},
        {"code": "LOIN", "label": "Sans position", "kind": "interne"},
    ]
    flux_data["flows"] = [
        {"num": 1, "from": "CLIENT", "to": "VENTE", "label": "a"},
        {"num": 2, "from": "VENTE", "to": "CLIENT", "label": "b"},
        {"num": 3, "from": "VENTE", "to": "CLIENT", "label": "c"},
        {"num": 4, "from": "VENTE", "to": "CHEF", "label": "d"},
        {"num": 5, "from": "CHEF", "to": "VENTE", "label": "e"},
        {"num": 6, "from": "LOIN", "to": "VENTE", "label": "f"},
    ]
    flux_data["layout"] = {"positions": {"CLIENT": [2, 8], "VENTE": [0, 0], "CHEF": [6, 0], "LOIN": [9, 9]}}
    dot = flows_to_dot(load_study(make_study(flux=flux_data, mcd=None)).flows["vue"])
    assert '"domaine" [shape=box' in dot
    assert '"externes" [shape=box' in dot
    assert "labelloc=b" in dot  # the external frame's title stays clear of incoming flows
    assert '"X:VENTE" -> "X:CLIENT" [label="2, 3", tailport=se]' in dot
    assert '"X:CLIENT" -> "X:VENTE" [label="1", headport=sw]' in dot
    assert '"X:VENTE" -> "X:CHEF" [label="4", tailport=s, headport=s]' in dot
    assert '"X:CHEF" -> "X:VENTE" [label="5", tailport=n, headport=n]' in dot


def test_pinned_flows_horizontal_external_and_missing_positions(
    make_study: Callable[..., Path], flux_data: dict[str, Any]
) -> None:
    flux_data["flows"].append({"num": 3, "from": "CLIENT", "to": "VENTE", "label": "x"})
    flux_data["layout"] = {"positions": {"CLIENT": [8, 0], "VENTE": [0, 0]}}
    dot = flows_to_dot(load_study(make_study(flux=flux_data, mcd=None)).flows["vue"])
    assert '"X:VENTE" -> "X:CLIENT" [label="2", tailport=n]' in dot
    assert '"X:CLIENT" -> "X:VENTE" [label="1, 3", headport=s]' in dot
    flux_data["layout"] = {"positions": {"CLIENT": [8, 0]}}
    partial = flows_to_dot(load_study(make_study(flux=flux_data, mcd=None)).flows["vue"])
    assert "->" not in partial
    assert '"domaine"' not in partial
    assert '"externes" [shape=box' in partial  # CLIENT still framed


# --- geometry and metrics ------------------------------------------------------------------


def test_segments() -> None:
    assert segments_cross(((0, 0), (2, 2)), ((0, 2), (2, 0)))
    assert not segments_cross(((0, 0), (1, 1)), ((1, 1), (2, 0)))  # touching at an end
    assert crossing_point(((0, 0), (2, 2)), ((0, 2), (2, 0))) == pytest.approx((1, 1))
    assert crossing_point(((0, 0), (1, 0)), ((0, 1), (1, 1))) is None
    box = (10.0, 10.0, 20.0, 20.0)
    assert segment_hits_box(((0, 15), (30, 15)), box)
    assert segment_hits_box(((12, 12), (14, 14)), box)  # inside
    assert segment_hits_box(((15, 15), (40, 40)), box)  # leaving
    assert not segment_hits_box(((0, 0), (30, 5)), box)
    assert not segment_hits_box(((0, 0), (1, 1)), (0, 0, 2, 2), shrink=5)  # degenerate after shrinking
    assert boxes_overlap((0, 0, 10, 10), (5, 5, 15, 15))
    assert not boxes_overlap((0, 0, 10, 10), (10.5, 0, 20, 10))


def _json(edges: list[dict[str, Any]], width: float = 400, height: float = 300) -> dict[str, Any]:
    return {
        "bb": f"0,0,{width},{height}",
        "objects": [
            {"_gvid": 0, "name": "A", "pos": "50,50", "width": 1, "height": 0.5},
            {"_gvid": 1, "name": "B", "pos": "350,50", "width": 1, "height": 0.5},
            {"_gvid": 2, "name": "C", "pos": "50,250", "width": 1, "height": 0.5},
            {"_gvid": 3, "name": "D", "pos": "350,250", "width": 1, "height": 0.5},
            {"_gvid": 4, "name": "M", "pos": "200,150", "width": 0.5, "height": 0.5},
            {"_gvid": 5, "name": "domaine", "pos": "200,150", "width": 6, "height": 4},
            {"_gvid": 6, "name": "cluster", "nodes": [0, 1]},
        ],
        "edges": edges,
    }


def test_measure() -> None:
    m = measure(
        "d",
        _json(
            [
                {"tail": 0, "head": 3, "pos": "e,350,250 50,50 350,250"},
                {"tail": 1, "head": 2, "pos": "s,350,50 350,50 50,250"},
            ]
        ),
    )
    assert m.crossings == 1
    assert m.through == 2  # both diagonals pass over M
    assert m.overlaps == 0
    assert m.font_pt == 10.0
    assert not m.rotated
    assert any(d.startswith("croisement") for d in m.details)


def test_measure_shared_endpoint_and_rotation() -> None:
    lines = [
        {"tail": 0, "head": 1, "pos": "50,50 350,50"},
        {"tail": 0, "head": 2, "pos": "50,50 50,250"},
    ]
    m = measure("d", _json(lines, width=1600, height=400))
    assert m.crossings == 0
    assert m.rotated
    assert m.font_pt == pytest.approx(round(10 * (24 / 2.54 * 72) / 1600, 1))


def test_measure_overlap() -> None:
    data = _json([])
    data["objects"][4]["pos"] = "60,55"
    assert measure("d", data).overlaps == 1


def test_thresholds(tmp_path: Path) -> None:
    assert load_thresholds(None) == (Thresholds(), {})
    assert load_thresholds(tmp_path / "absent.yaml") == (Thresholds(), {})
    config = dump(
        tmp_path / "q.yaml",
        {"defaults": {"min_font_pt": 8, "reason": "x"}, "diagrams": {"vue-mcd": {"max_crossings": 2, "reason": "y"}}},
    )
    defaults, per = load_thresholds(config)
    assert defaults.min_font_pt == 8
    assert per["vue-mcd"] == Thresholds(min_font_pt=8, max_crossings=2)
    bad = Metrics("d", 1, 1, 5.0, False, 3, 2, 1)
    assert len(violations(bad, Thresholds())) == 4
    assert violations(Metrics("d", 1, 1, 9.0, False, 0, 0, 0), Thresholds()) == []


def test_quality_cli_without_sources(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["quality", str(tmp_path)]) == 1
    assert "Aucun fichier .dot" in capsys.readouterr().err


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz non installé")
def test_quality_cli(
    make_study: Callable[..., Path],
    laid_out: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    out = tmp_path / "gen"
    cli.main(["build", str(make_study(mcd=laid_out)), str(out)])
    capsys.readouterr()
    assert cli.main(["quality", str(out), "--config", str(tmp_path / "none.yaml")]) == 0
    assert "vue-mcd" in capsys.readouterr().out
    strict = dump(tmp_path / "q.yaml", {"defaults": {"min_font_pt": 50}})
    assert cli.main(["quality", str(out), "--config", str(strict), "--details"]) == 1
    assert "texte" in capsys.readouterr().out


def test_layout_of_requires_graphviz(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from merise import quality

    monkeypatch.setattr(quality.shutil, "which", lambda _: None)
    with pytest.raises(RuntimeError, match="Graphviz"):
        quality.layout_of(tmp_path / "x.dot")
