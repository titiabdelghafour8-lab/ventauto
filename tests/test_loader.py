from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from merise.loader import ModelError, load_mcd, load_study
from merise.model import ActorKind, AttrType, RuleKind

from .conftest import dump


def test_load_study(make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]) -> None:
    study = load_study(make_study(mcd=mcd_data, flux=flux_data))
    mcd = study.mcds["vue"]
    assert [e.code for e in mcd.entities] == ["CLIENT", "COMMANDE"]
    assert mcd.entities[1].attributes[1].type is AttrType.DECIMAL
    assert str(mcd.associations[0].roles[1].card) == "1,1"
    assert study.flows["vue"].actors[0].kind is ActorKind.EXTERNAL
    assert study.rules[1].kind is RuleKind.PROCESSING
    assert study.rule_codes == {"RG01", "RG02"}
    assert study.hypothesis_codes == {"H01"}


def test_study_without_rule_files(make_study: Callable[..., Path], mcd_data: dict[str, Any]) -> None:
    study = load_study(make_study(mcd=mcd_data, rules=None, hypotheses=None))
    assert study.rules == ()
    assert study.hypotheses == ()


def test_missing_directory(tmp_path: Path) -> None:
    with pytest.raises(ModelError, match="introuvable"):
        load_study(tmp_path / "nope")


def _load(tmp_path: Path, data: Any) -> None:
    load_mcd(dump(tmp_path / "mcd.yaml", data))


def test_unknown_key_is_rejected(tmp_path: Path, mcd_data: dict[str, Any]) -> None:
    mcd_data["entities"][0]["attributs"] = []
    with pytest.raises(ModelError, match="inconnue") as info:
        _load(tmp_path, mcd_data)
    assert "entities[CLIENT]" in info.value.where


def test_missing_required_key(tmp_path: Path, mcd_data: dict[str, Any]) -> None:
    del mcd_data["entities"][0]["label"]
    with pytest.raises(ModelError, match="'label' absente"):
        _load(tmp_path, mcd_data)


@pytest.mark.parametrize(
    ("patch", "message"),
    [
        ({"type": "money"}, "invalide"),
        ({"type": "enum"}, "liste 'values'"),
        ({"values": ["A"]}, "n'est permis que"),
        ({"length": -1}, "entier positif"),
        ({"length": True}, "entier positif"),
        ({"identifier": "yes"}, "true/false"),
        ({"label": ["x"]}, "texte"),
    ],
)
def test_attribute_errors(tmp_path: Path, mcd_data: dict[str, Any], patch: dict[str, Any], message: str) -> None:
    mcd_data["entities"][0]["attributes"][1].update(patch)
    with pytest.raises(ModelError, match=message):
        _load(tmp_path, mcd_data)


def test_bad_cardinality(tmp_path: Path, mcd_data: dict[str, Any]) -> None:
    mcd_data["associations"][0]["roles"][0]["card"] = "2,n"
    with pytest.raises(ModelError, match="cardinalité minimale"):
        _load(tmp_path, mcd_data)


@pytest.mark.parametrize(
    ("key", "value", "message"),
    [("entities", {"a": 1}, "liste"), ("entities", ["x"], "objet attendu")],
)
def test_structure_errors(tmp_path: Path, mcd_data: dict[str, Any], key: str, value: Any, message: str) -> None:
    mcd_data[key] = value
    with pytest.raises(ModelError, match=message):
        _load(tmp_path, mcd_data)


def test_codes_must_be_list(tmp_path: Path, mcd_data: dict[str, Any]) -> None:
    mcd_data["entities"][0]["rules"] = "RG01"
    with pytest.raises(ModelError, match="liste de codes"):
        _load(tmp_path, mcd_data)


def test_invalid_yaml(tmp_path: Path) -> None:
    path = tmp_path / "mcd.yaml"
    path.write_text("entities: [unclosed", encoding="utf-8")
    with pytest.raises(ModelError, match="YAML invalide"):
        load_mcd(path)


def test_flow_number_must_be_int(
    make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]
) -> None:
    flux_data["flows"][0]["num"] = "1"
    with pytest.raises(ModelError, match="'num' doit être un entier"):
        load_study(make_study(mcd=mcd_data, flux=flux_data))


def test_rule_kind_is_checked(make_study: Callable[..., Path], mcd_data: dict[str, Any]) -> None:
    rules = {"rules": [{"code": "RG01", "kind": "autre", "text": "t", "source": "s"}]}
    with pytest.raises(ModelError, match="'kind'"):
        load_study(make_study(mcd=mcd_data, rules=rules))


def test_full_featured_mcd(tmp_path: Path, mcd_data: dict[str, Any]) -> None:
    mcd_data["specializations"] = [{"parent": "CLIENT", "children": ["COMMANDE"], "kind": "XT"}]
    mcd_data["constraints"] = [{"code": "CI1", "kind": "I", "description": "d", "associations": ["PASSER"]}]
    mcd_data["calculated"] = [{"code": "total", "label": "Total", "formula": "a + b"}]
    mcd = load_mcd(dump(tmp_path / "mcd.yaml", mcd_data))
    assert mcd.specializations[0].kind.value == "XT"
    assert mcd.constraints[0].associations == ("PASSER",)
    assert mcd.calculated[0].formula == "a + b"


def test_view_needs_entities(tmp_path: Path, mcd_data: dict[str, Any]) -> None:
    mcd_data["views"] = [{"code": "v", "label": "Vue", "entities": []}]
    with pytest.raises(ModelError, match="au moins une entité"):
        _load(tmp_path, mcd_data)
