"""Load a MERISE study from YAML files.

Layout of a model directory::

    model/
      regles.yaml          # business rules (RGxx)
      hypotheses.yaml      # complementary hypotheses (Hxx)
      <view>/mcd.yaml      # one MCD per view, e.g. actuel/, futur/
      <view>/flux.yaml     # one flow diagram per view

Parsing is strict: unknown keys are errors, so a typo never silently drops data.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any, TypeVar

import yaml

from .model import (
    Actor,
    ActorKind,
    Association,
    Attribute,
    AttrType,
    CalculatedData,
    Cardinality,
    Constraint,
    ConstraintKind,
    Entity,
    Flow,
    FlowDiagram,
    Hypothesis,
    Layout,
    Mcd,
    McdView,
    Role,
    Rule,
    RuleKind,
    Specialization,
    SpecKind,
    Study,
    TableVolume,
    VolumeSpec,
)

T = TypeVar("T")


class ModelError(Exception):
    """A model file cannot be parsed; ``where`` locates the faulty node."""

    def __init__(self, where: str, message: str) -> None:
        super().__init__(f"{where}: {message}")
        self.where = where
        self.message = message


class _Node:
    """A YAML mapping with location tracking and strict key consumption."""

    def __init__(self, data: Any, where: str) -> None:
        if not isinstance(data, Mapping):
            raise ModelError(where, f"objet attendu, trouvé {type(data).__name__}")
        self._data: Mapping[str, Any] = data
        self.where = where

    def req(self, key: str) -> Any:
        if key not in self._data or self._data[key] is None:
            raise ModelError(self.where, f"clé obligatoire '{key}' absente")
        return self._data[key]

    def opt(self, key: str, default: Any = None) -> Any:
        value = self._data.get(key)
        return default if value is None else value

    def str_(self, key: str, default: str | None = None) -> str:
        value = self.req(key) if default is None else self.opt(key, default)
        if not isinstance(value, (str, int)) or isinstance(value, bool):
            raise ModelError(self.where, f"'{key}' doit être un texte")
        return str(value).strip()

    def bool_(self, key: str) -> bool:
        value = self.opt(key, False)
        if not isinstance(value, bool):
            raise ModelError(self.where, f"'{key}' doit être true/false")
        return value

    def int_(self, key: str) -> int | None:
        value = self.opt(key)
        if value is None:
            return None
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ModelError(self.where, f"'{key}' doit être un entier positif")
        return value

    def codes(self, key: str) -> tuple[str, ...]:
        value = self.opt(key, [])
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            raise ModelError(self.where, f"'{key}' doit être une liste de codes")
        return tuple(value)

    def items(self, key: str, parse: Callable[[_Node], T], *, required: bool = False) -> tuple[T, ...]:
        raw = self.req(key) if required else self.opt(key, [])
        if not isinstance(raw, list):
            raise ModelError(self.where, f"'{key}' doit être une liste")
        out: list[T] = []
        for i, item in enumerate(raw):
            ident = item.get("code", item.get("num", i)) if isinstance(item, Mapping) else i
            out.append(parse(_Node(item, f"{self.where}.{key}[{ident}]")))
        return tuple(out)

    def only(self, *allowed: str) -> None:
        unknown = sorted(set(self._data) - set(allowed))
        if unknown:
            raise ModelError(self.where, f"clé(s) inconnue(s) : {', '.join(unknown)}")


def _enum(enum_cls: type[Any], value: str, node: _Node, key: str) -> Any:
    try:
        return enum_cls(value)
    except ValueError:
        allowed = ", ".join(repr(m.value) for m in enum_cls)
        raise ModelError(node.where, f"'{key}' = {value!r} invalide (attendu : {allowed})") from None


def _attribute(n: _Node) -> Attribute:
    n.only("code", "label", "type", "length", "precision", "scale", "values", "identifier", "optional", "description")
    attr_type = _enum(AttrType, n.str_("type"), n, "type")
    values = n.codes("values")
    if attr_type is AttrType.ENUM and not values:
        raise ModelError(n.where, "un type 'enum' exige une liste 'values' non vide")
    if attr_type is not AttrType.ENUM and values:
        raise ModelError(n.where, "'values' n'est permis que pour le type 'enum'")
    return Attribute(
        code=n.str_("code"),
        label=n.str_("label"),
        type=attr_type,
        length=n.int_("length"),
        precision=n.int_("precision"),
        scale=n.opt("scale"),
        values=values,
        identifier=n.bool_("identifier"),
        optional=n.bool_("optional"),
        description=n.str_("description", ""),
    )


def _entity(n: _Node) -> Entity:
    n.only("code", "label", "description", "attributes", "rules", "hypotheses")
    return Entity(
        code=n.str_("code"),
        label=n.str_("label"),
        description=n.str_("description", ""),
        attributes=n.items("attributes", _attribute),
        rules=n.codes("rules"),
        hypotheses=n.codes("hypotheses"),
    )


def _role(n: _Node) -> Role:
    n.only("entity", "card", "label", "identifying")
    try:
        card = Cardinality.parse(n.str_("card"))
    except ValueError as exc:
        raise ModelError(n.where, str(exc)) from None
    return Role(
        entity=n.str_("entity"),
        card=card,
        label=n.str_("label", ""),
        identifying=n.bool_("identifying"),
    )


def _association(n: _Node) -> Association:
    n.only("code", "label", "description", "roles", "attributes", "rules", "hypotheses")
    return Association(
        code=n.str_("code"),
        label=n.str_("label"),
        description=n.str_("description", ""),
        roles=n.items("roles", _role, required=True),
        attributes=n.items("attributes", _attribute),
        rules=n.codes("rules"),
        hypotheses=n.codes("hypotheses"),
    )


def _specialization(n: _Node) -> Specialization:
    n.only("parent", "children", "kind", "rules")
    return Specialization(
        parent=n.str_("parent"),
        children=n.codes("children"),
        kind=_enum(SpecKind, n.str_("kind", ""), n, "kind"),
        rules=n.codes("rules"),
    )


def _constraint(n: _Node) -> Constraint:
    n.only("code", "kind", "description", "associations", "entities", "rules")
    return Constraint(
        code=n.str_("code"),
        kind=_enum(ConstraintKind, n.str_("kind"), n, "kind"),
        description=n.str_("description"),
        associations=n.codes("associations"),
        entities=n.codes("entities"),
        rules=n.codes("rules"),
    )


def _calculated(n: _Node) -> CalculatedData:
    n.only("code", "label", "formula", "rules")
    return CalculatedData(code=n.str_("code"), label=n.str_("label"), formula=n.str_("formula"), rules=n.codes("rules"))


def _mcd(n: _Node) -> Mcd:
    n.only(
        "name",
        "description",
        "entities",
        "associations",
        "specializations",
        "constraints",
        "calculated",
        "views",
        "mld",
        "layout",
    )
    return Mcd(
        name=n.str_("name"),
        description=n.str_("description", ""),
        entities=n.items("entities", _entity, required=True),
        associations=n.items("associations", _association),
        specializations=n.items("specializations", _specialization),
        constraints=n.items("constraints", _constraint),
        calculated=n.items("calculated", _calculated),
        views=n.items("views", _view),
        mld=n.bool_("mld"),
        layout=_layout(n),
    )


def _layout(parent: _Node) -> Layout | None:
    raw = parent.opt("layout")
    if raw is None:
        return None
    n = _Node(raw, f"{parent.where}.layout")
    n.only("scale", "positions")
    scale = n.opt("scale", 0.6)
    if not isinstance(scale, (int, float)) or isinstance(scale, bool) or not 0.1 <= scale <= 3:
        raise ModelError(n.where, "'scale' doit être un nombre entre 0,1 et 3")
    return Layout(_positions(n.req("positions"), n.where), float(scale))


def _positions(raw: Any, where: str) -> dict[str, tuple[float, float]]:
    if not isinstance(raw, Mapping):
        raise ModelError(where, "'positions' associe un code à [x, y]")
    parsed: dict[str, tuple[float, float]] = {}
    for code, xy in raw.items():
        ok = isinstance(xy, list) and len(xy) == 2
        if not ok or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in xy):
            raise ModelError(where, f"position de '{code}' : [x, y] numériques attendus")
        parsed[str(code)] = (float(xy[0]), float(xy[1]))
    return parsed


def _view(n: _Node) -> McdView:
    n.only("code", "label", "entities", "context", "positions")
    entities = n.codes("entities")
    if not entities:
        raise ModelError(n.where, "une vue doit lister au moins une entité")
    positions = _positions(n.opt("positions", {}), n.where) if n.opt("positions") is not None else {}
    return McdView(
        code=n.str_("code"), label=n.str_("label"), entities=entities, positions=positions, context=n.codes("context")
    )


def _actor(n: _Node) -> Actor:
    n.only("code", "label", "kind", "description")
    return Actor(
        code=n.str_("code"),
        label=n.str_("label"),
        kind=_enum(ActorKind, n.str_("kind"), n, "kind"),
        description=n.str_("description", ""),
    )


def _flow(n: _Node) -> Flow:
    n.only("num", "from", "to", "label", "frequency", "document")
    num = n.req("num")
    if not isinstance(num, int) or isinstance(num, bool):
        raise ModelError(n.where, "'num' doit être un entier")
    return Flow(
        num=num,
        source=n.str_("from"),
        target=n.str_("to"),
        label=n.str_("label"),
        frequency=n.str_("frequency", ""),
        document=n.str_("document", ""),
    )


def _flow_diagram(n: _Node) -> FlowDiagram:
    n.only("name", "domain", "description", "actors", "flows", "layout")
    return FlowDiagram(
        name=n.str_("name"),
        domain=n.str_("domain"),
        description=n.str_("description", ""),
        actors=n.items("actors", _actor, required=True),
        flows=n.items("flows", _flow, required=True),
        layout=_layout(n),
    )


def _count(n: _Node, key: str) -> int:
    value = n.opt(key, 0)
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ModelError(n.where, f"'{key}' doit être un entier positif ou nul")
    return value


def _table_volume(n: _Node) -> TableVolume:
    n.only("table", "stock", "per_year", "basis")
    return TableVolume(
        table=n.str_("table"), stock=_count(n, "stock"), per_year=_count(n, "per_year"), basis=n.str_("basis")
    )


def _volumes(n: _Node) -> VolumeSpec:
    n.only("horizon_years", "index_overhead", "tables")
    years = n.int_("horizon_years")
    overhead = n.opt("index_overhead", 0.0)
    if years is None:
        raise ModelError(n.where, "'horizon_years' obligatoire")
    if not isinstance(overhead, (int, float)) or isinstance(overhead, bool) or not 0 <= overhead <= 2:
        raise ModelError(n.where, "'index_overhead' doit être une fraction entre 0 et 2")
    return VolumeSpec(years, float(overhead), n.items("tables", _table_volume, required=True))


def _rule(n: _Node) -> Rule:
    n.only("code", "text", "source", "kind")
    return Rule(
        code=n.str_("code"),
        text=n.str_("text"),
        source=n.str_("source"),
        kind=_enum(RuleKind, n.str_("kind"), n, "kind"),
    )


def _hypothesis(n: _Node) -> Hypothesis:
    n.only("code", "text", "justification")
    return Hypothesis(code=n.str_("code"), text=n.str_("text"), justification=n.str_("justification"))


def _read(path: Path) -> _Node:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ModelError(str(path), f"YAML invalide : {exc}") from None
    return _Node(data, path.as_posix())


def load_mcd(path: Path) -> Mcd:
    return _mcd(_read(path))


def load_flow_diagram(path: Path) -> FlowDiagram:
    return _flow_diagram(_read(path))


def load_study(root: Path) -> Study:
    """Load every model file under ``root``."""
    if not root.is_dir():
        raise ModelError(str(root), "répertoire de modèle introuvable")

    rules: tuple[Rule, ...] = ()
    hypotheses: tuple[Hypothesis, ...] = ()
    if (root / "regles.yaml").exists():
        node = _read(root / "regles.yaml")
        node.only("rules")
        rules = node.items("rules", _rule, required=True)
    if (root / "hypotheses.yaml").exists():
        node = _read(root / "hypotheses.yaml")
        node.only("hypotheses")
        hypotheses = node.items("hypotheses", _hypothesis, required=True)

    mcds: dict[str, Mcd] = {}
    flows: dict[str, FlowDiagram] = {}
    volumes: dict[str, VolumeSpec] = {}
    from .treatments import Mct, Mot, load_mct, load_mot

    mcts: dict[str, Mct] = {}
    mots: dict[str, Mot] = {}
    for view in sorted(p for p in root.iterdir() if p.is_dir()):
        if (view / "volumes.yaml").exists():
            volumes[view.name] = _volumes(_read(view / "volumes.yaml"))
        if (view / "mct.yaml").exists():
            mcts[view.name] = load_mct(view / "mct.yaml")
        if (view / "mot.yaml").exists():
            mots[view.name] = load_mot(view / "mot.yaml")
        if (view / "mcd.yaml").exists():
            mcds[view.name] = load_mcd(view / "mcd.yaml")
        if (view / "flux.yaml").exists():
            flows[view.name] = load_flow_diagram(view / "flux.yaml")
    return Study(rules=rules, hypotheses=hypotheses, mcds=mcds, flows=flows, volumes=volumes, mcts=mcts, mots=mots)
