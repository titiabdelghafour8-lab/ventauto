from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from merise.loader import load_study
from merise.model import Study
from merise.render_dot import flows_to_dot, mcd_to_dot
from merise.render_md import flows_markdown, hypotheses_markdown, mcd_dictionary, rules_markdown


def _study(make_study: Callable[..., Path], mcd: dict[str, Any], flux: dict[str, Any]) -> Study:
    mcd["entities"].append(
        {
            "code": "LIGNE",
            "label": "Ligne",
            "attributes": [{"code": "num_ligne", "label": "n", "type": "integer", "identifier": True}],
        }
    )
    mcd["entities"].append({"code": "VIP", "label": "Client VIP", "attributes": []})
    mcd["associations"] += [
        {
            "code": "CONTENIR",
            "label": "contient",
            "roles": [
                {"entity": "COMMANDE", "card": "1,n"},
                {"entity": "LIGNE", "card": "1,1", "identifying": True, "label": "détail"},
            ],
        },
        {
            "code": "SUIVRE",
            "label": "suit",
            "roles": [{"entity": "CLIENT", "card": "0,n"}, {"entity": "COMMANDE", "card": "0,n"}],
            "attributes": [{"code": "note", "label": "Note", "type": "string", "length": 20}],
        },
    ]
    mcd["specializations"] = [{"parent": "CLIENT", "children": ["VIP"], "kind": "X", "rules": ["RG01"]}]
    mcd["constraints"] = [
        {"code": "CI1", "kind": "I", "description": "inclusion", "associations": ["PASSER", "SUIVRE"]},
        {"code": "CI2", "kind": "V", "description": "valeur", "entities": ["COMMANDE"]},
        {"code": "CI3", "kind": "CIF", "description": "fonctionnelle", "associations": ["SUIVRE"]},
    ]
    mcd["calculated"] = [{"code": "total", "label": "Total", "formula": "Σ montant", "rules": ["RG01"]}]
    return load_study(make_study(mcd=mcd, flux=flux))


def test_mcd_dot(make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]) -> None:
    dot = mcd_to_dot(_study(make_study, mcd_data, flux_data).mcds["vue"])
    assert dot.startswith("// MCD test")
    assert '"E:CLIENT" [shape=plaintext' in dot
    assert "<U>num_client</U>" in dot
    assert '"A:CONTENIR" -- "E:LIGNE" [label="1,1 (R)\\ndétail"' in dot
    assert "<B>SUIVRE</B><BR/>note" in dot
    assert '"S:CLIENT" [shape=triangle, label="X"' in dot
    assert '"C:CI1" -- "A:SUIVRE" [style=dashed' in dot
    assert "C:CI2" not in dot  # value constraints are documented, not drawn
    assert '"C:CI3" [shape=circle, label="CIF"' in dot
    assert dot.rstrip().endswith("}")


def test_mcd_dot_is_deterministic(
    make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]
) -> None:
    mcd = _study(make_study, mcd_data, flux_data).mcds["vue"]
    assert mcd_to_dot(mcd) == mcd_to_dot(mcd)


def test_flows_dot(make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]) -> None:
    dot = flows_to_dot(_study(make_study, mcd_data, flux_data).flows["vue"])
    cluster = dot.split("subgraph cluster_domain")[1].split("  }")[0]
    assert '"X:VENTE"' in cluster
    assert '"X:CLIENT"' not in cluster
    assert 'style="filled,dashed"' in dot
    assert '"X:VENTE" -> "X:CLIENT" [label="2", tooltip="Facture | avoir"]' in dot


def test_mcd_dictionary(make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]) -> None:
    study = _study(make_study, mcd_data, flux_data)
    md = mcd_dictionary(study.mcds["vue"])
    assert md.startswith("<!-- Généré par merise")
    assert "## Entités (4)" in md
    assert "hérité de `CLIENT`" in md
    assert "COMMANDE (1,n) ; LIGNE (1,1 R)" in md
    assert "| `montant` | Montant | Décimal(10,2) | COMMANDE |  | ✔ |" in md
    assert "## Spécialisations" in md
    assert "## Contraintes d'intégrité" in md
    assert "| `total` | Total | Σ montant | RG01 |" in md


def test_dictionary_minimal_sections(make_study: Callable[..., Path], mcd_data: dict[str, Any]) -> None:
    mcd_data["description"] = "Une description."
    md = mcd_dictionary(load_study(make_study(mcd=mcd_data)).mcds["vue"])
    assert "Une description." in md
    assert "Spécialisations" not in md
    assert "Données calculées" not in md


def test_rules_and_hypotheses(
    make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]
) -> None:
    study = _study(make_study, mcd_data, flux_data)
    rules = rules_markdown(study.rules, study)
    assert "| RG01 | Un client passe des commandes. | Données | §1 | vue:CLIENT, vue:spécialisation CLIENT" in rules
    assert "| RG02 | Les factures sont éditées. | Traitements | §2 |  |" in rules
    assert "| RG01 |" in rules_markdown(study.rules)
    assert "| H01 | Une hypothèse. | Parce que. |" in hypotheses_markdown(study.hypotheses)


def test_flows_markdown(flux_data: dict[str, Any], make_study: Callable[..., Path]) -> None:
    flux_data["description"] = "Desc."
    flux_data["flows"].append({"num": 3, "from": "VENTE", "to": "INCONNU", "label": "x"})
    md = flows_markdown(load_study(make_study(flux=flux_data, mcd=None)).flows["vue"])
    assert "Desc." in md
    assert "| 2 | Service vente | Client | Facture \\| avoir |" in md
    assert "| 3 | Service vente | INCONNU | x |" in md


def test_mcd_view_dot(make_study: Callable[..., Path], mcd_data: dict[str, Any], flux_data: dict[str, Any]) -> None:
    from merise.model import McdView

    mcd = _study(make_study, mcd_data, flux_data).mcds["vue"]
    dot = mcd_to_dot(mcd, McdView("ventes", "ventes", ("COMMANDE", "LIGNE"), context=("CLIENT",)))
    assert 'label="MCD test — ventes"' in dot
    assert '"E:COMMANDE" [shape=plaintext' in dot
    assert '"E:CLIENT" [shape=box, style=dashed' in dot  # declared context, linked through PASSER
    assert "A:SUIVRE" in dot
    assert "A:PASSER" in dot
    bare = mcd_to_dot(mcd, McdView("ventes", "ventes", ("COMMANDE", "LIGNE")))
    assert "E:CLIENT" not in bare
    assert "A:PASSER" not in bare
    assert "E:VIP" not in dot  # unrelated to the view
    assert "S:CLIENT" not in dot  # specialisation of an entity outside the view
    assert "C:CI1" not in dot  # constraints belong to the whole MCD
