"""Quality gate on the real Ventauto model (``model/``)."""

from __future__ import annotations

from merise.cli import generate
from merise.loader import load_study
from merise.model import Rule, RuleKind, Study
from merise.validate import rules_referenced, validate_study

from .conftest import ROOT

MODEL = ROOT / "model"
GENERATED = ROOT / "docs" / "generated"


def _study() -> Study:
    return load_study(MODEL)


def test_model_has_no_issue_at_all() -> None:
    assert [str(i) for i in validate_study(_study())] == []


def _from_statement(study: Study) -> list[Rule]:
    """Rules taken from the case statement (the others come from the orientation choices, L6)."""
    return [r for r in study.rules if not r.source.startswith("L6")]


def test_every_data_rule_is_in_its_mcd() -> None:
    study = _study()
    statement = {r.code for r in _from_statement(study) if r.kind is RuleKind.DATA}
    assert statement - rules_referenced(study.mcds["actuel"]) == set()
    every = {r.code for r in study.rules if r.kind is RuleKind.DATA}
    assert every - rules_referenced(study.mcds["futur"]) == set()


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


def test_l4_figures_match_the_model() -> None:
    """The counts written in deliverable L4 are those of the model."""
    import re

    study = _study()
    mcd = study.mcds["actuel"]
    text = (ROOT / "docs" / "etape1" / "04-mcd-actuel.md").read_text(encoding="utf-8")
    figures = text[text.index("## 4.8") :]

    def count(label: str) -> int:
        match = re.search(rf"(\d+) {label}", figures)
        assert match, label
        return int(match.group(1))

    statement = _from_statement(study)
    by_kind = {kind: sum(r.kind is kind for r in statement) for kind in RuleKind}
    assert count("entités") == len(mcd.entities)
    assert count("associations") == len(mcd.associations)
    assert count("contraintes") == len(mcd.constraints)
    assert count("données calculées") == len(mcd.calculated)
    assert count("règles de gestion") == len(statement)
    assert count("portant sur les données") == by_kind[RuleKind.DATA]
    assert count("sur les traitements") == by_kind[RuleKind.PROCESSING]
    assert count("d'organisation") == by_kind[RuleKind.ORGANISATION]


def test_l3_central_actor_figures_match_the_flows() -> None:
    flux = _study().flows["actuel"]
    via_chef = [f.num for f in flux.flows if "CHEF" in (f.source, f.target)]
    text = (ROOT / "docs" / "etape1" / "03-flux-actuel.md").read_text(encoding="utf-8")
    assert f"{len(via_chef)} des {len(flux.flows)} flux le traversent" in text
    assert "(" + ", ".join(map(str, via_chef)) + ")" in text


def test_l8_figures_match_the_model() -> None:
    from merise.mld import derive

    mcd = _study().mcds["futur"]
    text = (ROOT / "docs" / "etape1" / "08-mcd-mld.md").read_text(encoding="utf-8")
    assert f"compte {len(mcd.entities)} entités" in text
    assert f"et {len(mcd.associations)} associations" in text
    assert f"complet ({len(derive(mcd).tables)} tables)" in text


def test_future_treatments_are_consistent() -> None:
    from merise.treatments import validate_mct, validate_mot

    study = _study()
    mct, mot = study.mcts["futur"], study.mots["futur"]
    assert list(validate_mct(mct, study.mcds["futur"], study)) == []
    assert list(validate_mot(mot, mct)) == []
    assert mot.process == "P2"
