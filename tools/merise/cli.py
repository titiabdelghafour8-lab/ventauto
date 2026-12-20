"""Command line: ``python -m merise <check|build|render> ...``."""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from .loader import ModelError, load_study
from .mld import derive
from .model import Study
from .render_dot import flows_to_dot, mcd_to_dot
from .render_md import flows_markdown, hypotheses_markdown, mcd_dictionary, rules_markdown
from .render_mld import mld_markdown, volumes_markdown
from .render_treatments import mct_markdown, mct_to_dot, mot_markdown, mot_to_dot, validation_markdown
from .validate import Severity, has_errors, validate_study
from .volumes import estimate

GENERATED_SUFFIXES = (".dot", ".md")


def generate(study: Study) -> dict[str, str]:
    """Map of relative output path → file content for the whole study."""
    files: dict[str, str] = {}
    if study.rules:
        files["regles.md"] = rules_markdown(study.rules, study)
    if study.hypotheses:
        files["hypotheses.md"] = hypotheses_markdown(study.hypotheses)
    for view, mcd in study.mcds.items():
        files[f"{view}/mcd.dot"] = mcd_to_dot(mcd)
        for part in mcd.views:
            files[f"{view}/mcd-{part.code}.dot"] = mcd_to_dot(mcd, part)
        if mcd.mld:
            mld = derive(mcd)
            files[f"{view}/mld.md"] = mld_markdown(mld)
            if view in study.volumes:
                files[f"{view}/volumes.md"] = volumes_markdown(
                    estimate(mld, study.volumes[view]), title=f"Récapitulatif des volumes — {mld.name}"
                )
        files[f"{view}/mcd.md"] = mcd_dictionary(mcd)
    for view, mct in study.mcts.items():
        for process in mct.processes:
            files[f"{view}/goe-{process.code.lower()}.dot"] = mct_to_dot(mct, process, goe=True)
            files[f"{view}/mct-{process.code.lower()}.dot"] = mct_to_dot(mct, process)
        files[f"{view}/mct.md"] = mct_markdown(mct)
        mot = study.mots.get(view)
        if mot is not None:
            files[f"{view}/mot.dot"] = mot_to_dot(mot)
            files[f"{view}/mot.md"] = mot_markdown(mot, mct)
        if view in study.mcds:
            files[f"{view}/validation.md"] = validation_markdown(study, study.mcds[view], mct, mot)
    for view, diagram in study.flows.items():
        files[f"{view}/flux.dot"] = flows_to_dot(diagram)
        files[f"{view}/flux.md"] = flows_markdown(diagram)
    return files


def _existing(out: Path) -> set[str]:
    if not out.exists():
        return set()
    return {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file() and p.suffix in GENERATED_SUFFIXES}


def _load_valid(model: Path, *, strict: bool) -> Study | None:
    try:
        study = load_study(model)
    except ModelError as exc:
        print(f"[LOAD] erreur — {exc}", file=sys.stderr)
        return None
    issues = validate_study(study)
    for issue in issues:
        print(issue, file=sys.stderr if issue.severity is Severity.ERROR else sys.stdout)
    errors = has_errors(issues)
    if errors or (strict and issues):
        return None
    return study


def cmd_check(args: argparse.Namespace) -> int:
    study = _load_valid(args.model, strict=args.strict)
    if study is None:
        return 1
    n_entities = sum(len(m.entities) for m in study.mcds.values())
    n_assoc = sum(len(m.associations) for m in study.mcds.values())
    print(
        f"OK — {len(study.mcds)} MCD ({n_entities} entités, {n_assoc} associations), "
        f"{len(study.flows)} diagramme(s) de flux, {len(study.rules)} règles, "
        f"{len(study.hypotheses)} hypothèses"
    )
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    study = _load_valid(args.model, strict=args.strict)
    if study is None:
        return 1
    files = generate(study)
    out: Path = args.out
    stale = _existing(out) - set(files)
    changed = sorted(
        rel
        for rel, content in files.items()
        if not (out / rel).exists() or (out / rel).read_text(encoding="utf-8") != content
    )

    if args.check:
        for rel in changed:
            print(f"périmé : {rel}", file=sys.stderr)
        for rel in sorted(stale):
            print(f"orphelin : {rel}", file=sys.stderr)
        if changed or stale:
            print("La documentation générée n'est pas à jour : lancer `python -m merise build`.", file=sys.stderr)
            return 1
        print(f"OK — {len(files)} fichiers générés à jour")
        return 0

    for rel in changed:
        target = out / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(files[rel], encoding="utf-8", newline="\n")
    for rel in stale:
        (out / rel).unlink()
    print(f"{len(changed)} fichier(s) écrit(s), {len(stale)} supprimé(s), {len(files)} au total")
    return 0


STAMP = "<!-- merise-source-sha256: {} -->"


def source_hash(src: Path) -> str:
    """Hash of a DOT source, independent of the platform's line endings."""
    return hashlib.sha256(src.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _image_path(src_root: Path, src: Path, out: Path, fmt: str) -> Path:
    rel = src.relative_to(src_root).with_suffix("")
    return out / f"{rel.as_posix().replace('/', '-')}.{fmt}"


def _stamp_svg(svg: Path, digest: str) -> None:
    """Record the DOT source hash in the SVG so that staleness is checkable without Graphviz."""
    lines = svg.read_text(encoding="utf-8").splitlines()
    at = 1 if lines and lines[0].startswith("<?xml") else 0
    lines.insert(at, STAMP.format(digest))
    svg.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def _dot_sources(roots: Sequence[Path]) -> list[tuple[Path, Path]]:
    """``(root, file)`` for every DOT file under the given roots, in a stable order."""
    return [(root, src) for root in roots for src in sorted(root.rglob("*.dot"))]


def _check_images(sources: list[tuple[Path, Path]], out: Path) -> int:
    expected = {_image_path(root, src, out, "svg"): source_hash(src) for root, src in sources}
    problems = [f"orphelin : {svg}" for svg in sorted(out.glob("*.svg")) if svg not in expected]
    for svg, digest in expected.items():
        if not svg.exists():
            problems.append(f"manquant : {svg}")
        elif STAMP.format(digest) not in svg.read_text(encoding="utf-8"):
            problems.append(f"périmé : {svg}")
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print("Images périmées : lancer `python -m merise render`.", file=sys.stderr)
        return 1
    print(f"OK — {len(expected)} image(s) à jour")
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    sources = _dot_sources(args.src)
    if not sources:
        print(f"Aucun fichier .dot dans {', '.join(map(str, args.src))}", file=sys.stderr)
        return 1
    if args.check:
        return _check_images(sources, args.out)
    dot = shutil.which("dot")
    if dot is None:
        print("Graphviz (`dot`) introuvable dans le PATH.", file=sys.stderr)
        return 1
    for root, src in sources:
        for fmt in args.formats:
            target = _image_path(root, src, args.out, fmt)
            target.parent.mkdir(parents=True, exist_ok=True)
            extra = ["-Gdpi=160"] if fmt == "png" else []
            subprocess.run([dot, f"-T{fmt}", *extra, "-o", str(target), str(src)], check=True)
            if fmt == "svg":
                _stamp_svg(target, source_hash(src))
            print(f"rendu : {target}")
    return 0


def cmd_quality(args: argparse.Namespace) -> int:
    from .quality import layout_of, load_thresholds, measure, violations

    sources = _dot_sources(args.src)
    if not sources:
        print(f"Aucun fichier .dot dans {', '.join(map(str, args.src))}", file=sys.stderr)
        return 1
    defaults, per = load_thresholds(args.config)
    failed = 0
    print(f"{'diagramme':38} {'texte':>7} {'crois.':>6} {'trav.':>5} {'chev.':>5}  verdict")
    for root, src in sources:
        name = _image_path(root, src, Path(), "svg").stem
        metrics = measure(name, layout_of(src))
        problems = violations(metrics, per.get(name, defaults))
        failed += bool(problems)
        turned = " ↻" if metrics.rotated else ""
        verdict = "OK" if not problems else "ÉCHEC : " + " ; ".join(problems)
        print(
            f"{name:38} {metrics.font_pt:>5}pt{turned:2} {metrics.crossings:>4} {metrics.through:>5} "
            f"{metrics.overlaps:>5}  {verdict}"
        )
        if args.details and problems:
            for detail in metrics.details:
                print(f"    {detail}")
    if failed:
        print(f"{failed} diagramme(s) en dessous du seuil de lisibilité.", file=sys.stderr)
    return 1 if failed else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="merise", description="Outillage MERISE de Ventauto")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="valider le modèle")
    p_check.add_argument("model", type=Path)
    p_check.add_argument("--strict", action="store_true", help="les avertissements font échouer")
    p_check.set_defaults(func=cmd_check)

    p_build = sub.add_parser("build", help="générer DOT et Markdown")
    p_build.add_argument("model", type=Path)
    p_build.add_argument("out", type=Path)
    p_build.add_argument("--check", action="store_true", help="vérifier sans écrire (CI)")
    p_build.add_argument("--strict", action="store_true", help="les avertissements font échouer")
    p_build.set_defaults(func=cmd_build)

    p_render = sub.add_parser("render", help="rendre les .dot en images (Graphviz)")
    p_render.add_argument("src", type=Path, nargs="+", help="répertoires contenant des .dot")
    p_render.add_argument("-o", "--out", type=Path, required=True, help="répertoire des images")
    p_render.add_argument("--formats", nargs="+", default=["svg"], choices=["svg", "png", "pdf"])
    p_render.add_argument("--check", action="store_true", help="vérifier que les SVG correspondent aux sources")
    p_render.set_defaults(func=cmd_render)

    p_quality = sub.add_parser("quality", help="mesurer la lisibilité des diagrammes (Graphviz)")
    p_quality.add_argument("src", type=Path, nargs="+", help="répertoires contenant des .dot")
    p_quality.add_argument("--config", type=Path, default=Path("model/qualite.yaml"))
    p_quality.add_argument("--details", action="store_true", help="lister les éléments en cause")
    p_quality.set_defaults(func=cmd_quality)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")  # French output on Windows consoles
    args = build_parser().parse_args(argv)
    code: int = args.func(args)
    return code
