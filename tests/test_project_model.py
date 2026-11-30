"""Quality gate on the real Ventauto model (``model/``)."""

from __future__ import annotations

from merise.cli import generate
from merise.loader import load_study
from merise.model import RuleKind, Study
from merise.validate import rules_referenced, validate_study

from .conftest import ROOT

MODEL = ROOT / "model"
GENERATED = ROOT / "docs" / "generated"


def _study() -> Study:
    return load_study(MODEL)


def test_model_has_no_issue_at_all() -> None:
    assert [str(i) for i in validate_study(_study())] == []


def test_every_data_rule_is_in_the_current_mcd() -> None:
    study = _study()
    data_rules = {r.code for r in study.rules if r.kind is RuleKind.DATA}
    assert data_rules - rules_referenced(study.mcds["actuel"]) == set()


def test_statement_volumes_are_reflected() -> None:
    """Key objects of the statement exist in the current MCD."""
    mcd = _study().mcds["actuel"]
    expected = {
        "TERRITOIRE",
        "CHEF_TERRITOIRE",
        "VENDEUR",
        "CLIENT_PROSPECT",
        "MODELE",
        "OPTION",
        "RAPPORT_VISITE",
        "COMMANDE",
        "RELEVE_COMMANDES",
        "FACTURE",
        "CONSTRUCTEUR",
    }
    assert expected <= {e.code for e in mcd.entities}


def test_option_is_identified_relative_to_model() -> None:
    mcd = _study().mcds["actuel"]
    assoc = next(a for a in mcd.associations if a.code == "PROPOSER_OPTION")
    role = next(r for r in assoc.roles if r.entity == "OPTION")
    assert role.identifying
    assert str(role.card) == "1,1"


def test_external_actors_are_client_and_manufacturer() -> None:
    flux = _study().flows["actuel"]
    assert {a.code for a in flux.actors if a.kind.value == "externe"} == {"CLIENT", "CONSTRUCTEUR"}


def test_generated_documentation_is_up_to_date() -> None:
    for rel, content in generate(_study()).items():
        path = GENERATED / rel
        assert path.exists(), f"{rel} manquant : lancer `python -m merise build model docs/generated`"
        assert path.read_text(encoding="utf-8") == content, f"{rel} périmé"
