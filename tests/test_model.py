from __future__ import annotations

import pytest

from merise.model import Attribute, AttrType, Cardinality, Entity, Mcd, Specialization, SpecKind


@pytest.mark.parametrize(
    ("text", "lo", "hi", "rendered"),
    [("0,1", 0, 1, "0,1"), ("1,1", 1, 1, "1,1"), ("0,n", 0, None, "0,n"), ("1, N", 1, None, "1,n")],
)
def test_cardinality_parse(text: str, lo: int, hi: int | None, rendered: str) -> None:
    card = Cardinality.parse(text)
    assert (card.min, card.max) == (lo, hi)
    assert str(card) == rendered
    assert card.is_functional is (hi == 1)


@pytest.mark.parametrize("text", ["1", "2,n", "0,2", "1,1,1", "n,1"])
def test_cardinality_rejects_invalid(text: str) -> None:
    with pytest.raises(ValueError, match="cardinalité"):
        Cardinality.parse(text)


@pytest.mark.parametrize(
    ("attr", "label"),
    [
        (Attribute("a", "A", AttrType.STRING, length=10), "Texte(10)"),
        (Attribute("a", "A", AttrType.STRING), "Texte"),
        (Attribute("a", "A", AttrType.DECIMAL, precision=12, scale=2), "Décimal(12,2)"),
        (Attribute("a", "A", AttrType.DECIMAL, precision=5), "Décimal(5,0)"),
        (Attribute("a", "A", AttrType.DECIMAL), "Décimal"),
        (Attribute("a", "A", AttrType.ENUM, values=("X", "Y")), "Énuméré{X, Y}"),
        (Attribute("a", "A", AttrType.INTEGER), "Entier"),
        (Attribute("a", "A", AttrType.TEXT), "Texte long"),
        (Attribute("a", "A", AttrType.DATE), "Date"),
        (Attribute("a", "A", AttrType.BOOLEAN), "Booléen"),
    ],
)
def test_type_label(attr: Attribute, label: str) -> None:
    assert attr.type_label() == label


def test_mcd_lookups() -> None:
    parent = Entity("P", "Parent", (Attribute("id", "Id", AttrType.INTEGER, identifier=True),), rules=("RG1",))
    child = Entity("C", "Child", (Attribute("x", "X", AttrType.DATE),))
    mcd = Mcd(
        "m",
        (parent, child),
        (),
        specializations=(Specialization("P", ("C",), SpecKind.PARTITION, rules=("RG2",)),),
    )
    assert mcd.entity("P") is parent
    assert mcd.entity("missing") is None
    assert mcd.parent_of("C") == "P"
    assert mcd.parent_of("P") is None
    assert parent.identifier[0].code == "id"
    assert set(mcd.rule_references()) == {("P", "RG1"), ("spécialisation P", "RG2")}
