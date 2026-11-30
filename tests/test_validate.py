from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from merise.loader import load_study
from merise.validate import Issue, Severity, has_errors, validate_study


@pytest.fixture
def issues_for(
    make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]
) -> Callable[..., list[Issue]]:
    def _issues(mcd: dict[str, Any] | None = None, flux: dict[str, Any] | None = None, **kw: Any) -> list[Issue]:
        return validate_study(load_study(make_study(mcd=mcd or mcd_data, flux=flux or flux_data, **kw)))

    return _issues


def codes(issues: list[Issue]) -> set[str]:
    return {i.code for i in issues}


def test_valid_model_has_no_issue(issues_for: Callable[..., list[Issue]]) -> None:
    assert issues_for() == []


def _entity(mcd: dict[str, Any], code: str) -> dict[str, Any]:
    entity: dict[str, Any] = next(e for e in mcd["entities"] if e["code"] == code)
    return entity


def test_duplicate_codes(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd_data["associations"][0]["code"] = "CLIENT"
    assert "MCD001" in codes(issues_for(mcd_data))


def test_property_used_twice(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    _entity(mcd_data, "COMMANDE")["attributes"].append({"code": "nom_client", "label": "x", "type": "date"})
    issues = issues_for(mcd_data)
    assert "MCD002" in codes(issues)
    assert has_errors(issues)


def test_entity_without_identifier(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    _entity(mcd_data, "CLIENT")["attributes"][0]["identifier"] = False
    assert "MCD003" in codes(issues_for(mcd_data))


def test_optional_identifier(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    _entity(mcd_data, "CLIENT")["attributes"][0]["optional"] = True
    assert "MCD005" in codes(issues_for(mcd_data))


def test_unknown_entity_and_single_role(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd_data["associations"].append({"code": "SOLO", "label": "s", "roles": [{"entity": "GHOST", "card": "0,n"}]})
    assert {"MCD006", "MCD007"} <= codes(issues_for(mcd_data))


def test_properties_on_functional_binary(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd_data["associations"][0]["attributes"] = [{"code": "date_passage", "label": "d", "type": "date"}]
    issues = issues_for(mcd_data)
    assert "MCD008" in codes(issues)
    assert any("COMMANDE" in i.message for i in issues if i.code == "MCD008")


def test_relative_identification_requires_1_1(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd_data["associations"][0]["roles"][0]["identifying"] = True
    assert "MCD009" in codes(issues_for(mcd_data))


def test_isolated_entity_warning(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd_data["entities"].append(
        {
            "code": "SEUL",
            "label": "s",
            "attributes": [{"code": "id_seul", "label": "i", "type": "integer", "identifier": True}],
        }
    )
    issues = issues_for(mcd_data)
    assert [i.severity for i in issues if i.code == "MCD010"] == [Severity.WARNING]
    assert not has_errors(issues)


def _with_subtypes(mcd: dict[str, Any]) -> dict[str, Any]:
    mcd["entities"] += [
        {
            "code": "PARTICULIER",
            "label": "p",
            "attributes": [{"code": "cin", "label": "c", "type": "string", "length": 10}],
        },
        {
            "code": "SOCIETE",
            "label": "s",
            "attributes": [{"code": "ice", "label": "i", "type": "string", "length": 15}],
        },
    ]
    mcd["specializations"] = [
        {"parent": "CLIENT", "children": ["PARTICULIER", "SOCIETE"], "kind": "XT", "rules": ["RG01"]}
    ]
    return mcd


def test_specialization_is_valid(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    assert issues_for(_with_subtypes(mcd_data)) == []


def test_subtype_with_identifier(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd = _with_subtypes(mcd_data)
    _entity(mcd, "SOCIETE")["attributes"][0]["identifier"] = True
    assert "MCD004" in codes(issues_for(mcd))


def test_specialization_errors(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd = _with_subtypes(mcd_data)
    mcd["specializations"] += [
        {"parent": "SOCIETE", "children": ["PARTICULIER", "FANTOME"], "kind": "X"},
        {"parent": "PARTICULIER", "children": ["CLIENT"], "kind": "T"},
    ]
    found = codes(issues_for(mcd))
    assert {"MCD011", "MCD012"} <= found


def test_constraint_references(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd_data["constraints"] = [
        {
            "code": "CI1",
            "kind": "I",
            "description": "d",
            "associations": ["NOPE"],
            "entities": ["GHOST"],
            "rules": ["RG99"],
        }
    ]
    issues = [i for i in issues_for(mcd_data) if i.where.endswith("CI1")]
    assert {i.code for i in issues} == {"MCD013", "MCD014"}
    assert len(issues) == 3


def test_unknown_rule_and_hypothesis(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    _entity(mcd_data, "CLIENT")["hypotheses"] = ["H99"]
    mcd_data["associations"][0]["rules"] = ["RG42"]
    mcd_data["calculated"] = [{"code": "t", "label": "t", "formula": "f", "rules": ["RG77"]}]
    messages = [i.message for i in issues_for(mcd_data) if i.code == "MCD014"]
    assert len(messages) == 3


def test_identifier_on_association(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd_data["associations"][0]["roles"][1]["card"] = "0,n"
    mcd_data["associations"][0]["attributes"] = [
        {"code": "id_passage", "label": "i", "type": "integer", "identifier": True}
    ]
    assert codes(issues_for(mcd_data)) == {"MCD015"}


def test_incomplete_types(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    attrs = _entity(mcd_data, "COMMANDE")["attributes"]
    attrs += [{"code": "ref", "label": "r", "type": "string"}, {"code": "taux", "label": "t", "type": "decimal"}]
    issues = [i for i in issues_for(mcd_data) if i.code == "MCD016"]
    assert len(issues) == 2
    assert all(i.severity is Severity.WARNING for i in issues)


def test_one_to_one_warning(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd_data["associations"][0]["roles"][0]["card"] = "1,1"
    assert codes(issues_for(mcd_data)) == {"MCD017"}


def test_flow_errors(issues_for: Callable[..., list[Issue]], flux_data: dict[str, Any]) -> None:
    flux_data["actors"] += [
        {"code": "VENTE", "label": "doublon", "kind": "interne"},
        {"code": "BANQUE", "label": "Banque", "kind": "externe"},
        {"code": "OISIF", "label": "Oisif", "kind": "interne"},
    ]
    flux_data["flows"] += [
        {"num": 2, "from": "CLIENT", "to": "BANQUE", "label": "externe→externe"},
        {"num": 7, "from": "VENTE", "to": "VENTE", "label": "boucle"},
        {"num": 8, "from": "VENTE", "to": "GHOST", "label": "inconnu"},
    ]
    assert codes(issues_for(flux=flux_data)) == {
        "FLX001",
        "FLX002",
        "FLX003",
        "FLX004",
        "FLX005",
        "FLX006",
        "FLX007",
    }


def test_duplicate_rules_and_orphan_data_rule(issues_for: Callable[..., list[Issue]]) -> None:
    rules = {
        "rules": [
            {"code": "RG01", "kind": "donnees", "text": "t", "source": "s"},
            {"code": "RG01", "kind": "donnees", "text": "t", "source": "s"},
            {"code": "RG03", "kind": "donnees", "text": "orpheline", "source": "s"},
        ]
    }
    hypotheses = {"hypotheses": [{"code": "H01", "text": "t", "justification": "j"}] * 2}
    issues = issues_for(rules=rules, hypotheses=hypotheses)
    assert [i.code for i in issues].count("STU001") == 2
    assert [i.where for i in issues if i.code == "STU002"] == ["RG03"]


def test_issue_str() -> None:
    issue = Issue("MCD001", Severity.ERROR, "m", "msg")
    assert str(issue) == "[MCD001] erreur — m : msg"


def test_views(issues_for: Callable[..., list[Issue]], mcd_data: dict[str, Any]) -> None:
    mcd_data["views"] = [
        {"code": "v1", "label": "Vue 1", "entities": ["CLIENT", "GHOST"]},
        {"code": "v1", "label": "Doublon", "entities": ["CLIENT"]},
    ]
    issues = issues_for(mcd_data)
    assert [i.code for i in issues if i.code == "MCD018"] == ["MCD018", "MCD018"]
    assert [i.where for i in issues if i.code == "MCD019"] == ["MCD test › COMMANDE"]
