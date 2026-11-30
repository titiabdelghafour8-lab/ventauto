from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from merise import cli
from merise.loader import ModelError, load_study
from merise.mld import Mld, MldError, attribute_size, derive
from merise.model import Attribute, AttrType, Mcd, VolumeSpec
from merise.render_mld import mld_markdown, schema_line, volumes_markdown
from merise.validate import validate_study
from merise.volumes import estimate, human_bytes

from .conftest import dump


def _attr(code: str, kind: str = "integer", **extra: Any) -> dict[str, Any]:
    return {"code": code, "label": code, "type": kind, **extra}


def _entity(code: str, *attrs: dict[str, Any]) -> dict[str, Any]:
    return {"code": code, "label": code, "attributes": list(attrs)}


def _assoc(code: str, *roles: tuple[str, str], identifying: str | None = None, **extra: Any) -> dict[str, Any]:
    return {
        "code": code,
        "label": code,
        "roles": [{"entity": e, "card": c, **({"identifying": True} if e == identifying else {})} for e, c in roles],
        **extra,
    }


@pytest.fixture
def shop() -> dict[str, Any]:
    """A small MCD exercising every translation rule."""
    return {
        "name": "MCD boutique",
        "mld": True,
        "entities": [
            _entity("CLIENT", _attr("num_client", identifier=True), _attr("nom", "string", length=40)),
            _entity("PRO", _attr("siret", "string", length=14)),
            _entity("COMMANDE", _attr("num_cde", identifier=True), _attr("date_cde", "date")),
            _entity("LIGNE", _attr("num_ligne", identifier=True), _attr("qte")),
            _entity("PRODUIT", _attr("ref", "string", length=10, identifier=True)),
            _entity("COULEUR", _attr("code_couleur", "string", length=5, identifier=True)),
            _entity("FACTURE", _attr("num_fact", identifier=True)),
            _entity("SEMAINE", _attr("lundi", "date", identifier=True)),
        ],
        "associations": [
            _assoc("PASSER", ("CLIENT", "0,n"), ("COMMANDE", "1,1")),
            _assoc("CONTENIR", ("COMMANDE", "1,n"), ("LIGNE", "1,1"), identifying="LIGNE"),
            _assoc("CONCERNER", ("LIGNE", "1,1"), ("PRODUIT", "0,n")),
            _assoc("EXTERIEUR", ("PRODUIT", "1,1"), ("COULEUR", "0,n")),
            _assoc("INTERIEUR", ("PRODUIT", "0,1"), ("COULEUR", "0,n")),
            _assoc("FACTURER", ("FACTURE", "1,1"), ("COMMANDE", "0,1")),
            _assoc("AIMER", ("CLIENT", "0,n"), ("PRODUIT", "0,n"), attributes=[_attr("note")]),
            _assoc("PLANIFIER", ("CLIENT", "0,n"), ("PRODUIT", "0,n"), ("SEMAINE", "0,n")),
        ],
        "specializations": [{"parent": "CLIENT", "children": ["PRO"], "kind": "X"}],
        "constraints": [
            {
                "code": "CIF1",
                "kind": "CIF",
                "description": "client, semaine → produit",
                "associations": ["PLANIFIER"],
                "entities": ["CLIENT", "SEMAINE"],
            }
        ],
    }


def _mld(make_study: Callable[..., Path], mcd: dict[str, Any]) -> Mld:
    return derive(load_study(make_study(mcd=mcd, rules=None, hypotheses=None)).mcds["vue"])


def test_entities_become_tables(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    mld = _mld(make_study, shop)
    assert mld.name == "MLD boutique"
    assert [t.name for t in mld.tables][:8] == [e["code"] for e in shop["entities"]]
    assert mld.table("PRODUIT").primary_key == ["ref"]


def test_subtype_shares_the_key(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    pro = _mld(make_study, shop).table("PRO")
    assert pro.primary_key == ["num_client"]
    assert pro.foreign_keys[0].table == "CLIENT"
    assert pro.foreign_keys[0].origin == "spécialisation"
    assert pro.origin == "sous-type de CLIENT"


def test_relative_identification(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    ligne = _mld(make_study, shop).table("LIGNE")
    assert ligne.primary_key == ["num_cde", "num_ligne"]
    assert ligne.foreign_keys[0].origin == "CONTENIR"
    assert "CONTENIR" not in {t.name for t in _mld(make_study, shop).tables}


def test_functional_association_becomes_foreign_key(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    mld = _mld(make_study, shop)
    commande = mld.table("COMMANDE")
    assert commande.column("num_client").nullable is False
    assert commande.foreign_keys[0].table == "CLIENT"
    facture = mld.table("FACTURE")
    assert facture.unique == [("num_cde",)]  # 1,1 — 0,1: one invoice per order


def test_foreign_keys_to_the_same_table_name_their_role(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    produit = _mld(make_study, shop).table("PRODUIT")
    assert produit.has("code_couleur_exterieur")
    assert produit.column("code_couleur_interieur").nullable is True  # 0,1 side


def test_many_to_many_and_cif(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    mld = _mld(make_study, shop)
    aimer = mld.table("AIMER")
    assert aimer.primary_key == ["num_client", "ref"]
    assert aimer.has("note")
    planifier = mld.table("PLANIFIER")
    assert planifier.primary_key == ["num_client", "lundi"]  # reduced by the CIF
    assert planifier.column("ref").nullable is False


def test_composite_keys_propagate(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    shop["associations"].append(_assoc("RETOURNER", ("LIGNE", "0,n"), ("SEMAINE", "0,n")))
    retour = _mld(make_study, shop).table("RETOURNER")
    assert retour.primary_key == ["num_cde", "num_ligne", "lundi"]


def test_name_collision_inside_association_table(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    shop["associations"].append(_assoc("PARRAINER", ("CLIENT", "0,n"), ("CLIENT", "0,n")))
    parrainer = _mld(make_study, shop).table("PARRAINER")
    assert [c.name for c in parrainer.columns] == ["num_client", "num_client_parrainer"]


def test_circular_identification_is_rejected() -> None:
    a = Mcd("m", (), ())
    assert derive(a).tables == ()
    from merise.model import Association, Cardinality, Entity, Role

    one = Cardinality(1, 1)
    e1 = Entity("A", "A", (Attribute("a", "a", AttrType.INTEGER, identifier=True),))
    e2 = Entity("B", "B", (Attribute("b", "b", AttrType.INTEGER, identifier=True),))
    loop = Mcd(
        "m",
        (e1, e2),
        (
            Association("AB", "ab", (Role("A", one, identifying=True), Role("B", Cardinality(0, None)))),
            Association("BA", "ba", (Role("B", one, identifying=True), Role("A", Cardinality(0, None)))),
        ),
    )
    with pytest.raises(MldError, match="circulaire"):
        derive(loop)


@pytest.mark.parametrize(
    ("attr", "size"),
    [
        (Attribute("a", "a", AttrType.INTEGER), 4),
        (Attribute("a", "a", AttrType.DECIMAL, precision=12, scale=2), 8),
        (Attribute("a", "a", AttrType.DECIMAL), 7),
        (Attribute("a", "a", AttrType.STRING, length=60), 60),
        (Attribute("a", "a", AttrType.STRING), 50),
        (Attribute("a", "a", AttrType.TEXT), 500),
        (Attribute("a", "a", AttrType.DATE), 7),
        (Attribute("a", "a", AttrType.BOOLEAN), 1),
        (Attribute("a", "a", AttrType.ENUM, values=("A", "ABCD")), 4),
    ],
)
def test_attribute_size(attr: Attribute, size: int) -> None:
    assert attribute_size(attr) == size


def test_mld_markdown(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    mld = _mld(make_study, shop)
    assert schema_line(mld.table("LIGNE")) == "**LIGNE** (**#num_cde**, **num_ligne**, qte, #ref)"
    md = mld_markdown(mld)
    assert "## Schéma relationnel" in md
    assert "| `num_cde` | Entier | ✔ | COMMANDE.num_cde | ✔ | CONTENIR → COMMANDE |" in md
    assert "Unicité : (num_cde)." in md


# --- volumes ---------------------------------------------------------------------------------


def _volumes(mld: Mld, **override: int) -> dict[str, Any]:
    return {
        "horizon_years": 2,
        "index_overhead": 0.5,
        "tables": [
            {"table": t.name, "stock": override.get(t.name, 10), "per_year": 5, "basis": "test"} for t in mld.tables
        ],
    }


def test_estimate(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    mld = _mld(make_study, shop)
    root = make_study(mcd=shop, rules=None, hypotheses=None)
    dump(root / "vue" / "volumes.yaml", _volumes(mld, PRODUIT=1000))
    study = load_study(root)
    assert validate_study(study) == []
    result = estimate(mld, study.volumes["vue"])
    produit = next(t for t in result.tables if t.table == "PRODUIT")
    assert produit.occurrences == 1010
    assert produit.row_size == 10 + 5 + 5
    assert result.total_volume == round(result.data_volume * 1.5)
    md = volumes_markdown(result, title="Volumes")
    assert md.index("| PRODUIT |") < md.index("| CLIENT |")  # largest first
    assert "**Volume total à prévoir**" in md


def test_estimate_requires_every_table(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    mld = _mld(make_study, shop)
    spec = _volumes(mld)
    spec["tables"] = [*spec["tables"][1:], {"table": "FANTOME", "basis": "x"}]
    root = make_study(mcd=shop, rules=None, hypotheses=None)
    dump(root / "vue" / "volumes.yaml", spec)
    study = load_study(root)
    messages = [i.message for i in validate_study(study) if i.code == "VOL002"]
    assert messages == ["table sans volume : CLIENT", "table inconnue : FANTOME"]
    with pytest.raises(ValueError, match="volumes incomplets"):
        estimate(mld, study.volumes["vue"])


def test_volumes_without_mld(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    shop["mld"] = False
    root = make_study(mcd=shop, rules=None, hypotheses=None)
    dump(root / "vue" / "volumes.yaml", {"horizon_years": 1, "tables": [{"table": "X", "basis": "x"}]})
    assert [i.code for i in validate_study(load_study(root))] == ["VOL001"]


def test_volumes_skipped_for_invalid_mcd(make_study: Callable[..., Path], shop: dict[str, Any]) -> None:
    shop["associations"].append(_assoc("BAD", ("GHOST", "0,n"), ("CLIENT", "0,n")))
    root = make_study(mcd=shop, rules=None, hypotheses=None)
    dump(root / "vue" / "volumes.yaml", {"horizon_years": 1, "tables": [{"table": "X", "basis": "x"}]})
    assert "VOL002" not in {i.code for i in validate_study(load_study(root))}


@pytest.mark.parametrize(
    ("spec", "message"),
    [
        ({"tables": [{"table": "X", "basis": "x"}]}, "horizon_years"),
        ({"horizon_years": 1, "index_overhead": 5, "tables": [{"table": "X", "basis": "x"}]}, "fraction"),
        ({"horizon_years": 1, "tables": [{"table": "X", "stock": -1, "basis": "x"}]}, "positif ou nul"),
    ],
)
def test_volume_spec_errors(
    make_study: Callable[..., Path], shop: dict[str, Any], spec: dict[str, Any], message: str
) -> None:
    root = make_study(mcd=shop, rules=None, hypotheses=None)
    dump(root / "vue" / "volumes.yaml", spec)
    with pytest.raises(ModelError, match=message):
        load_study(root)


@pytest.mark.parametrize(
    ("n", "text"),
    [(512, "512 o"), (2048, "2,0 Ko"), (5 * 1024**2, "5,0 Mo"), (3 * 1024**3, "3,00 Go")],
)
def test_human_bytes(n: int, text: str) -> None:
    assert human_bytes(n) == text


def test_cli_generates_mld_and_volumes(make_study: Callable[..., Path], shop: dict[str, Any], tmp_path: Path) -> None:
    root = make_study(mcd=shop, rules=None, hypotheses=None)
    dump(root / "vue" / "volumes.yaml", _volumes(_mld(make_study, shop)))
    files = cli.generate(load_study(root))
    assert {"vue/mld.md", "vue/volumes.md"} <= set(files)


def test_volume_spec_type() -> None:
    assert VolumeSpec(1, 0.0, ()).tables == ()
