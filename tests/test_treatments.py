from __future__ import annotations

import copy
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from merise import cli
from merise.loader import ModelError, load_study
from merise.model import Study
from merise.render_treatments import mct_markdown, mct_to_dot, mot_markdown, mot_to_dot, validation_markdown
from merise.validate import Issue, validate_study

from .conftest import dump

MCT: dict[str, Any] = {
    "name": "MCT test",
    "events": [
        {"code": "E1", "label": "Commande reçue", "kind": "externe"},
        {"code": "E2", "label": "Fin de mois", "kind": "temporel"},
        {"code": "I1", "label": "Commande enregistrée", "kind": "interne"},
        {"code": "R1", "label": "Facture émise", "kind": "resultat"},
        {"code": "R2", "label": "Commande refusée", "kind": "resultat"},
    ],
    "processes": [
        {
            "code": "P1",
            "label": "Vente",
            "operations": [
                {
                    "code": "OP1",
                    "label": "Enregistrer",
                    "sync": ["E1"],
                    "actions": ["Saisir"],
                    "data": {"CLIENT": "R", "COMMANDE": "C", "PASSER": "rc"[::-1].upper()},
                    "results": [{"event": "I1", "when": "conforme"}, {"event": "R2", "when": "non conforme"}],
                    "rules": ["RG01", "RG02"],
                },
                {
                    "code": "OP2",
                    "label": "Facturer",
                    "sync": ["I1", "E2"],
                    "logic": "ET",
                    "condition": "commande livrée",
                    "data": {"COMMANDE": "RU"},
                    "results": [{"event": "R1"}],
                },
            ],
        },
        {
            "code": "P2",
            "label": "Clients",
            "operations": [
                {
                    "code": "OP3",
                    "label": "Créer client",
                    "sync": ["E1"],
                    "data": {"CLIENT": "C"},
                    "results": [{"event": "R1"}],
                }
            ],
        },
    ],
}

MOT: dict[str, Any] = {
    "name": "MOT test",
    "process": "P1",
    "posts": [{"code": "VENDEUR", "label": "Vendeur"}, {"code": "SYS", "label": "Système"}],
    "phases": [
        {
            "code": "PH1",
            "label": "Saisir",
            "post": "VENDEUR",
            "nature": "conversationnel",
            "moment": "À la signature",
            "operations": ["OP1"],
            "tasks": ["Choisir", "Valider"],
            "inputs": ["Bon"],
            "outputs": ["Commande"],
        },
        {
            "code": "PH2",
            "label": "Facturer",
            "post": "SYS",
            "nature": "automatique",
            "moment": "Fin de mois",
            "operations": ["OP2"],
            "returns": [{"phase": "PH1", "when": "à corriger"}],
        },
    ],
}


@pytest.fixture
def treatments(make_study: Callable[..., Path], mcd_data: dict[str, Any]) -> Callable[..., Study]:
    def _make(mct: dict[str, Any] | None = None, mot: dict[str, Any] | None = None, *, with_mcd: bool = True) -> Study:
        root = make_study(mcd=mcd_data if with_mcd else None)
        dump(root / "vue" / "mct.yaml", mct if mct is not None else copy.deepcopy(MCT))
        if mot is not False:  # type: ignore[comparison-overlap]
            dump(root / "vue" / "mot.yaml", mot if mot is not None else copy.deepcopy(MOT))
        return load_study(root)

    return _make


def codes(issues: list[Issue]) -> list[str]:
    return sorted(i.code for i in issues)


def test_valid_treatments(treatments: Callable[..., Study]) -> None:
    study = treatments()
    assert validate_study(study) == []
    op1 = study.mcts["vue"].operations[0]
    assert op1.data == (("CLIENT", "R"), ("COMMANDE", "C"), ("PASSER", "CR"))
    assert study.mcts["vue"].event("I1") is not None
    assert study.mcts["vue"].event("nope") is None
    assert study.mots["vue"].phases[1].returns[0].event == "PH1"


@pytest.mark.parametrize(
    ("patch", "message"),
    [
        ({"data": {"COMMANDE": "X"}}, "accès invalide"),
        ({"data": ["COMMANDE"]}, "lettres CRUD"),
        ({"sync": []}, "au moins un événement"),
        ({"logic": "XOR"}, "'logic'"),
    ],
)
def test_operation_loading_errors(treatments: Callable[..., Study], patch: dict[str, Any], message: str) -> None:
    mct = copy.deepcopy(MCT)
    mct["processes"][0]["operations"][0].update(patch)
    with pytest.raises(ModelError, match=message):
        treatments(mct)


def test_mct_reference_errors(treatments: Callable[..., Study]) -> None:
    mct = copy.deepcopy(MCT)
    op1 = mct["processes"][0]["operations"][0]
    op1["sync"] = ["E1", "GHOST"]
    op1["data"]["FANTOME"] = "R"
    op1["rules"] = ["RG01", "RG02", "RG99"]
    mct["processes"][1]["operations"][0]["code"] = "OP1"
    assert codes(validate_study(treatments(mct))) == ["MCT001", "MCT002", "MCT006", "MCT007"]


def test_event_consistency(treatments: Callable[..., Study]) -> None:
    mct = copy.deepcopy(MCT)
    mct["events"] += [
        {"code": "I2", "label": "Jamais produit", "kind": "interne"},
        {"code": "I3", "label": "Jamais utilisé", "kind": "interne"},
        {"code": "E9", "label": "Sans effet", "kind": "externe"},
    ]
    mct["processes"][1]["operations"][0]["sync"] = ["E1", "I2"]
    mct["processes"][1]["operations"][0]["results"].append({"event": "I3"})
    assert codes(validate_study(treatments(mct))) == ["MCT003", "MCT004", "MCT005"]


def test_coverage_warnings(treatments: Callable[..., Study]) -> None:
    mct = copy.deepcopy(MCT)
    mct["processes"][0]["operations"][0]["rules"] = ["RG01"]  # RG02 (traitement) no longer handled
    mct["processes"][1]["operations"][0]["data"] = {"CLIENT": "R"}  # CLIENT no longer created
    assert codes(validate_study(treatments(mct))) == ["MCT008", "MCT009"]


def test_mct_without_mcd_skips_data_checks(treatments: Callable[..., Study]) -> None:
    study = treatments(with_mcd=False)
    assert not any(i.code in {"MCT006", "MCT008"} for i in validate_study(study))


def test_mot_errors(treatments: Callable[..., Study]) -> None:
    mot = copy.deepcopy(MOT)
    mot["phases"][0]["post"] = "INCONNU"
    mot["phases"][0]["operations"] = ["OP9"]
    mot["phases"][1]["returns"] = [{"phase": "PH9", "when": "x"}]
    assert codes(validate_study(treatments(mot=mot))) == ["MOT001", "MOT001", "MOT001", "MOT002"]


def test_mot_unknown_process(treatments: Callable[..., Study]) -> None:
    mot = copy.deepcopy(MOT)
    mot["process"] = "P9"
    assert codes(validate_study(treatments(mot=mot))) == ["MOT001"]


def test_mot_without_mct(make_study: Callable[..., Path], mcd_data: dict[str, Any]) -> None:
    root = make_study(mcd=mcd_data)
    dump(root / "vue" / "mot.yaml", MOT)
    assert codes(validate_study(load_study(root))) == ["MOT001"]


def test_nature_is_checked(treatments: Callable[..., Study]) -> None:
    mot = copy.deepcopy(MOT)
    mot["phases"][0]["nature"] = "magique"
    with pytest.raises(ModelError, match="'nature'"):
        treatments(mot=mot)


def test_mct_rendering(treatments: Callable[..., Study]) -> None:
    mct = treatments().mcts["vue"]
    dot = mct_to_dot(mct, mct.processes[0])
    assert '"V:E1" [shape=ellipse, style=filled' in dot
    assert '"V:E2" [shape=ellipse, style="filled,dashed"' in dot
    assert '"V:R1" [shape=ellipse' in dot
    assert 'shape=invhouse, label="ET\\ncommande livrée"' in dot
    assert 'PORT="r1">non conforme' in dot
    assert '"O:OP1":r1:s -> "V:R2"' in dot
    assert '"O:OP2":r0:s -> "V:R1"' in dot
    goe = mct_to_dot(mct, mct.processes[0], goe=True)
    assert "GOE" in goe
    assert 'label="non conforme"' in goe
    md = mct_markdown(mct)
    assert "| E2 | Fin de mois | temporel |" in md
    assert "| **OP2** Facturer | I1 ET E2 (commande livrée) |" in md
    assert "I1 si conforme ; R2 si non conforme" in md


def test_mot_rendering(treatments: Callable[..., Study]) -> None:
    study = treatments()
    mot, mct = study.mots["vue"], study.mcts["vue"]
    dot = mot_to_dot(mot)
    assert "subgraph cluster_VENDEUR" in dot
    assert '"P:PH1" -> "P:PH2";' in dot
    assert '"P:PH2" -> "P:PH1" [style=dashed, label="à corriger"];' in dot
    md = mot_markdown(mot, mct)
    assert "| **PH1** Saisir | À la signature | Vendeur | conversationnel | OP1 Enregistrer |" in md
    assert "- **Entrées** : Bon" in md
    assert "  2. Valider" in md
    assert "- **Sorties** : —" in md


def test_validation_matrix(treatments: Callable[..., Study]) -> None:
    study = treatments()
    md = validation_markdown(study, study.mcds["vue"], study.mcts["vue"], study.mots["vue"])
    assert "| `COMMANDE` | C | RU |  | ✔ |" in md
    assert "| `PASSER` |" not in md  # a 0,n-1,1 association becomes a foreign key, not an object
    assert md.count("| ✔ |") >= 6
    assert "✘" not in md


def test_validation_matrix_reports_failures(treatments: Callable[..., Study]) -> None:
    mct = copy.deepcopy(MCT)
    mct["processes"][1]["operations"][0]["data"] = {"CLIENT": "R"}
    study = treatments(mct, mot=False)
    md = validation_markdown(study, study.mcds["vue"], study.mcts["vue"], None)
    assert "| `CLIENT` | R |  | R | ✘ |" in md
    assert "| Chaque opération de la procédure VENTE est réalisée par une phase du MOT | ✘ |" in md


def test_cli_generates_treatment_files(treatments: Callable[..., Study]) -> None:
    files = cli.generate(treatments())
    assert {"vue/mct-p1.dot", "vue/mct-p2.dot", "vue/mct.md", "vue/mot.dot", "vue/mot.md", "vue/validation.md"} <= set(
        files
    )
