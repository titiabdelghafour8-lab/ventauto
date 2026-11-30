from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from merise import cli


@pytest.fixture
def model(make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]) -> Path:
    return make_study(mcd=mcd_data, flux=flux_data)


def test_check_ok(model: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["check", str(model)]) == 0
    assert "OK — 1 MCD (2 entités, 1 associations)" in capsys.readouterr().out


def test_check_reports_load_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["check", str(tmp_path / "missing")]) == 1
    assert "[LOAD]" in capsys.readouterr().err


def test_check_fails_on_error(
    make_study: Callable[..., Path], mcd_data: dict[str, Any], capsys: pytest.CaptureFixture[str]
) -> None:
    mcd_data["entities"][0]["attributes"][0]["identifier"] = False
    assert cli.main(["check", str(make_study(mcd=mcd_data))]) == 1
    assert "MCD003" in capsys.readouterr().err


def test_strict_fails_on_warning(
    make_study: Callable[..., Path], mcd_data: dict[str, Any], capsys: pytest.CaptureFixture[str]
) -> None:
    mcd_data["entities"][0]["attributes"].append({"code": "ref", "label": "r", "type": "string"})
    root = make_study(mcd=mcd_data)
    assert cli.main(["check", str(root)]) == 0
    assert cli.main(["check", str(root), "--strict"]) == 1
    assert "MCD016" in capsys.readouterr().out


def test_build_then_check(model: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "gen"
    assert cli.main(["build", str(model), str(out)]) == 0
    assert sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()) == [
        "hypotheses.md",
        "regles.md",
        "vue/flux.dot",
        "vue/flux.md",
        "vue/mcd.dot",
        "vue/mcd.md",
    ]
    assert cli.main(["build", str(model), str(out), "--check"]) == 0
    assert "6 fichiers générés à jour" in capsys.readouterr().out
    assert cli.main(["build", str(model), str(out)]) == 0
    assert "0 fichier(s) écrit(s)" in capsys.readouterr().out


def test_build_check_detects_drift(model: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "gen"
    cli.main(["build", str(model), str(out)])
    (out / "vue" / "mcd.dot").write_text("modifié", encoding="utf-8")
    (out / "ancien.md").write_text("orphelin", encoding="utf-8")
    capsys.readouterr()
    assert cli.main(["build", str(model), str(out), "--check"]) == 1
    err = capsys.readouterr().err
    assert "périmé : vue/mcd.dot" in err
    assert "orphelin : ancien.md" in err
    assert cli.main(["build", str(model), str(out)]) == 0
    assert not (out / "ancien.md").exists()


def test_build_refuses_invalid_model(make_study: Callable[..., Path], mcd_data: dict[str, Any], tmp_path: Path) -> None:
    mcd_data["associations"][0]["roles"][0]["entity"] = "GHOST"
    out = tmp_path / "gen"
    assert cli.main(["build", str(make_study(mcd=mcd_data)), str(out)]) == 1
    assert not out.exists()


def test_render_without_graphviz(model: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    out = tmp_path / "gen"
    cli.main(["build", str(model), str(out)])
    monkeypatch.setattr(shutil, "which", lambda _: None)
    assert cli.main(["render", str(out), "-o", str(tmp_path / "img")]) == 1


def test_render_without_sources(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(shutil, "which", lambda _: "dot")
    assert cli.main(["render", str(tmp_path), "-o", str(tmp_path / "img")]) == 1


def test_render_invokes_graphviz(model: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    out = tmp_path / "gen"
    cli.main(["build", str(model), str(out)])
    calls: list[list[str]] = []
    monkeypatch.setattr(shutil, "which", lambda _: "dot")

    def fake_run(cmd: list[str], check: bool) -> None:
        calls.append(cmd)
        Path(cmd[cmd.index("-o") + 1]).write_text('<?xml version="1.0"?>\n<svg/>\n', encoding="utf-8")

    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    assert cli.main(["render", str(out), "-o", str(tmp_path / "img"), "--formats", "svg", "png"]) == 0
    targets = sorted(Path(c[c.index("-o") + 1]).name for c in calls)
    assert targets == ["vue-flux.png", "vue-flux.svg", "vue-mcd.png", "vue-mcd.svg"]
    assert all("-Gdpi=160" in c for c in calls if c[1] == "-Tpng")


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz non installé")
def test_render_real_graphviz(model: Path, tmp_path: Path) -> None:
    out = tmp_path / "gen"
    cli.main(["build", str(model), str(out)])
    assert cli.main(["render", str(out), "-o", str(tmp_path / "img"), "--formats", "svg"]) == 0
    assert (tmp_path / "img" / "vue-mcd.svg").read_text(encoding="utf-8").lstrip().startswith("<?xml")


def test_module_entry_point(model: Path) -> None:
    import os
    import subprocess
    import sys

    env = {**os.environ, "PYTHONPATH": str(Path(cli.__file__).parents[1])}
    result = subprocess.run(
        [sys.executable, "-m", "merise", "check", str(model)], capture_output=True, text=True, env=env, check=False
    )
    assert result.returncode == 0, result.stderr


def test_svg_stamp_and_check(
    model: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    out, img = tmp_path / "gen", tmp_path / "img"
    cli.main(["build", str(model), str(out)])
    assert cli.main(["render", str(out), "-o", str(img), "--check"]) == 1  # nothing rendered yet

    def fake_run(cmd: list[str], check: bool) -> None:
        Path(cmd[cmd.index("-o") + 1]).write_text("<svg/>", encoding="utf-8")

    monkeypatch.setattr(shutil, "which", lambda _: "dot")
    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    assert cli.main(["render", str(out), "-o", str(img)]) == 0
    stamped = (img / "vue-mcd.svg").read_text(encoding="utf-8")
    assert stamped.startswith("<!-- merise-source-sha256: ")
    capsys.readouterr()
    assert cli.main(["render", str(out), "-o", str(img), "--check"]) == 0
    assert "2 image(s) à jour" in capsys.readouterr().out

    (out / "vue" / "mcd.dot").write_text("graph changed {}", encoding="utf-8")
    (img / "ancien.svg").write_text("<svg/>", encoding="utf-8")
    assert cli.main(["render", str(out), "-o", str(img), "--check"]) == 1
    err = capsys.readouterr().err
    assert "périmé" in err
    assert "orphelin" in err


def test_source_hash_ignores_line_endings(tmp_path: Path) -> None:
    unix, windows = tmp_path / "a.dot", tmp_path / "b.dot"
    unix.write_bytes(b"graph {\n}\n")
    windows.write_bytes(b"graph {\r\n}\r\n")
    assert cli.source_hash(unix) == cli.source_hash(windows)


def test_render_several_source_folders(
    model: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    out, extra, img = tmp_path / "gen", tmp_path / "sources", tmp_path / "img"
    cli.main(["build", str(model), str(out)])
    extra.mkdir()
    (extra / "organigramme.dot").write_text("digraph O {}", encoding="utf-8")

    def fake_run(cmd: list[str], check: bool) -> None:
        Path(cmd[cmd.index("-o") + 1]).write_text("<svg/>", encoding="utf-8")

    monkeypatch.setattr(shutil, "which", lambda _: "dot")
    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    assert cli.main(["render", str(out), str(extra), "-o", str(img)]) == 0
    assert sorted(p.name for p in img.glob("*.svg")) == ["organigramme.svg", "vue-flux.svg", "vue-mcd.svg"]
    capsys.readouterr()
    assert cli.main(["render", str(out), str(extra), "-o", str(img), "--check"]) == 0
    assert cli.main(["render", str(out), "-o", str(img), "--check"]) == 1  # organigramme seen as orphan
