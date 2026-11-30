from __future__ import annotations

import copy
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent

MINIMAL_MCD: dict[str, Any] = {
    "name": "MCD test",
    "entities": [
        {
            "code": "CLIENT",
            "label": "Client",
            "rules": ["RG01"],
            "attributes": [
                {"code": "num_client", "label": "Numéro", "type": "integer", "identifier": True},
                {"code": "nom_client", "label": "Nom", "type": "string", "length": 40},
            ],
        },
        {
            "code": "COMMANDE",
            "label": "Commande",
            "attributes": [
                {"code": "num_commande", "label": "Numéro", "type": "integer", "identifier": True},
                {"code": "montant", "label": "Montant", "type": "decimal", "precision": 10, "scale": 2},
            ],
        },
    ],
    "associations": [
        {
            "code": "PASSER",
            "label": "passe",
            "roles": [{"entity": "CLIENT", "card": "0,n"}, {"entity": "COMMANDE", "card": "1,1"}],
        }
    ],
}

MINIMAL_FLUX: dict[str, Any] = {
    "name": "Flux test",
    "domain": "Domaine",
    "actors": [
        {"code": "CLIENT", "label": "Client", "kind": "externe"},
        {"code": "VENTE", "label": "Service vente", "kind": "interne"},
    ],
    "flows": [
        {"num": 1, "from": "CLIENT", "to": "VENTE", "label": "Commande"},
        {"num": 2, "from": "VENTE", "to": "CLIENT", "label": "Facture | avoir"},
    ],
}

RULES: dict[str, Any] = {
    "rules": [
        {"code": "RG01", "kind": "donnees", "text": "Un client passe des commandes.", "source": "§1"},
        {"code": "RG02", "kind": "traitement", "text": "Les factures sont éditées.", "source": "§2"},
    ]
}

HYPOTHESES: dict[str, Any] = {"hypotheses": [{"code": "H01", "text": "Une hypothèse.", "justification": "Parce que."}]}


def dump(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return path


@pytest.fixture
def mcd_data() -> dict[str, Any]:
    return copy.deepcopy(MINIMAL_MCD)


@pytest.fixture
def flux_data() -> dict[str, Any]:
    return copy.deepcopy(MINIMAL_FLUX)


@pytest.fixture
def make_study(tmp_path: Path) -> Callable[..., Path]:
    """Write a model directory; ``None`` omits a file."""

    def _make(
        mcd: dict[str, Any] | None = None,
        flux: dict[str, Any] | None = None,
        rules: dict[str, Any] | None = RULES,
        hypotheses: dict[str, Any] | None = HYPOTHESES,
    ) -> Path:
        root = tmp_path / "model"
        root.mkdir(exist_ok=True)
        if rules is not None:
            dump(root / "regles.yaml", rules)
        if hypotheses is not None:
            dump(root / "hypotheses.yaml", hypotheses)
        if mcd is not None:
            dump(root / "vue" / "mcd.yaml", mcd)
        if flux is not None:
            dump(root / "vue" / "flux.yaml", flux)
        return root

    return _make
