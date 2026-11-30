"""Immutable domain objects describing a MERISE study.

The objects are pure data: loading lives in :mod:`merise.loader`, checks in
:mod:`merise.validate` and rendering in the ``render_*`` modules.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # process models live in their own module, which depends on this one
    from .treatments import Mct, Mot


class AttrType(StrEnum):
    INTEGER = "integer"
    DECIMAL = "decimal"
    STRING = "string"
    TEXT = "text"
    DATE = "date"
    BOOLEAN = "boolean"
    ENUM = "enum"


@dataclass(frozen=True)
class Attribute:
    code: str
    label: str
    type: AttrType
    length: int | None = None
    precision: int | None = None
    scale: int | None = None
    values: tuple[str, ...] = ()
    identifier: bool = False
    optional: bool = False
    description: str = ""

    def type_label(self) -> str:
        """Human readable type, e.g. ``Décimal(12,2)``."""
        match self.type:
            case AttrType.STRING:
                return f"Texte({self.length})" if self.length else "Texte"
            case AttrType.DECIMAL:
                if self.precision is not None:
                    return f"Décimal({self.precision},{self.scale or 0})"
                return "Décimal"
            case AttrType.ENUM:
                return "Énuméré{" + ", ".join(self.values) + "}"
            case AttrType.INTEGER:
                return "Entier"
            case AttrType.TEXT:
                return "Texte long"
            case AttrType.DATE:
                return "Date"
            case AttrType.BOOLEAN:
                return "Booléen"


@dataclass(frozen=True)
class Entity:
    code: str
    label: str
    attributes: tuple[Attribute, ...]
    description: str = ""
    rules: tuple[str, ...] = ()
    hypotheses: tuple[str, ...] = ()

    @property
    def identifier(self) -> tuple[Attribute, ...]:
        return tuple(a for a in self.attributes if a.identifier)


@dataclass(frozen=True)
class Cardinality:
    min: int  # 0 or 1
    max: int | None  # 1, or None for "n"

    @classmethod
    def parse(cls, text: str) -> Cardinality:
        parts = [p.strip() for p in str(text).split(",")]
        if len(parts) != 2:
            raise ValueError(f"cardinalité invalide '{text}' (attendu 'min,max')")
        lo, hi = parts
        if lo not in {"0", "1"}:
            raise ValueError(f"cardinalité minimale invalide '{lo}' dans '{text}'")
        if hi not in {"1", "n", "N"}:
            raise ValueError(f"cardinalité maximale invalide '{hi}' dans '{text}'")
        return cls(int(lo), None if hi in {"n", "N"} else 1)

    @property
    def is_functional(self) -> bool:
        """``x,1``: the entity participates at most once (functional dependency)."""
        return self.max == 1

    def __str__(self) -> str:
        return f"{self.min},{'n' if self.max is None else self.max}"


@dataclass(frozen=True)
class Role:
    entity: str
    card: Cardinality
    label: str = ""
    identifying: bool = False  # relative identification, written (1,1)(R)


@dataclass(frozen=True)
class Association:
    code: str
    label: str
    roles: tuple[Role, ...]
    attributes: tuple[Attribute, ...] = ()
    description: str = ""
    rules: tuple[str, ...] = ()
    hypotheses: tuple[str, ...] = ()

    @property
    def arity(self) -> int:
        return len(self.roles)


class SpecKind(StrEnum):
    """Constraint between subtypes of a specialisation."""

    PARTITION = "XT"  # exclusion + totality
    EXCLUSION = "X"
    TOTALITY = "T"
    NONE = ""


@dataclass(frozen=True)
class Specialization:
    parent: str
    children: tuple[str, ...]
    kind: SpecKind
    rules: tuple[str, ...] = ()


class ConstraintKind(StrEnum):
    INCLUSION = "I"
    EXCLUSION = "X"
    TOTALITY = "T"
    PARTITION = "XT"
    EQUALITY = "="
    FUNCTIONAL = "CIF"  # functional integrity constraint on an n-ary association
    VALUE = "V"  # value / business constraint not expressible graphically


@dataclass(frozen=True)
class Constraint:
    code: str
    kind: ConstraintKind
    description: str
    associations: tuple[str, ...] = ()
    entities: tuple[str, ...] = ()
    rules: tuple[str, ...] = ()


@dataclass(frozen=True)
class CalculatedData:
    """Data shown on documents but derived, therefore not stored in the MCD."""

    code: str
    label: str
    formula: str
    rules: tuple[str, ...] = ()


class RuleKind(StrEnum):
    """Which model must account for a business rule."""

    DATA = "donnees"  # must be referenced by the MCD
    PROCESSING = "traitement"  # referenced by the MCT/MOT (phase 2)
    ORGANISATION = "organisation"  # context only, no model element


@dataclass(frozen=True)
class Rule:
    code: str
    text: str
    source: str
    kind: RuleKind = RuleKind.DATA


@dataclass(frozen=True)
class Hypothesis:
    code: str
    text: str
    justification: str


@dataclass(frozen=True)
class Layout:
    """Author-controlled placement, as in MERISE design tools.

    Positions are in grid units (x to the right, y downwards); one unit is ``scale`` inches.
    Elements without a position (associations, specialisations) are placed from their neighbours.
    """

    positions: dict[str, tuple[float, float]]
    scale: float = 0.6

    def at(self, code: str) -> tuple[float, float] | None:
        return self.positions.get(code)


@dataclass(frozen=True)
class McdView:
    """A readable subset of a large MCD (one domain area), drawn on its own."""

    code: str
    label: str
    entities: tuple[str, ...]
    positions: dict[str, tuple[float, float]] = field(default_factory=dict)  # overrides of the MCD layout
    context: tuple[str, ...] = ()  # outside entities shown greyed, with their links to the view

    def scope(self, mcd: Mcd) -> tuple[set[str], list[Association]]:
        """Entities drawn and associations drawn: those whose every role is in the view or its context."""
        visible = set(self.entities) | set(self.context)
        drawn = [
            a
            for a in mcd.associations
            if all(r.entity in visible for r in a.roles) and any(r.entity in self.entities for r in a.roles)
        ]
        return visible, drawn


@dataclass(frozen=True)
class Mcd:
    name: str
    entities: tuple[Entity, ...]
    associations: tuple[Association, ...]
    specializations: tuple[Specialization, ...] = ()
    constraints: tuple[Constraint, ...] = ()
    calculated: tuple[CalculatedData, ...] = ()
    description: str = ""
    views: tuple[McdView, ...] = ()
    mld: bool = False  # derive the logical model (L8) for this MCD
    layout: Layout | None = None

    def entity(self, code: str) -> Entity | None:
        return next((e for e in self.entities if e.code == code), None)

    def parent_of(self, code: str) -> str | None:
        return next((s.parent for s in self.specializations if code in s.children), None)

    def rule_references(self) -> list[tuple[str, str]]:
        """``(model element, rule code)`` pairs for every business rule the MCD cites."""
        refs: list[tuple[str, str]] = []
        refs += [(e.code, r) for e in self.entities for r in e.rules]
        refs += [(a.code, r) for a in self.associations for r in a.rules]
        refs += [(c.code, r) for c in self.constraints for r in c.rules]
        refs += [(f"spécialisation {s.parent}", r) for s in self.specializations for r in s.rules]
        refs += [(d.code, r) for d in self.calculated for r in d.rules]
        return refs


class ActorKind(StrEnum):
    INTERNAL = "interne"
    EXTERNAL = "externe"


@dataclass(frozen=True)
class Actor:
    code: str
    label: str
    kind: ActorKind
    description: str = ""


@dataclass(frozen=True)
class Flow:
    num: int
    source: str
    target: str
    label: str
    frequency: str = ""
    document: str = ""


@dataclass(frozen=True)
class FlowDiagram:
    name: str
    domain: str
    actors: tuple[Actor, ...]
    flows: tuple[Flow, ...]
    description: str = ""
    layout: Layout | None = None


@dataclass(frozen=True)
class TableVolume:
    """Expected occurrences of one MLD table: current stock plus yearly growth."""

    table: str
    stock: int
    per_year: int
    basis: str

    def occurrences(self, years: int) -> int:
        return self.stock + self.per_year * years


@dataclass(frozen=True)
class VolumeSpec:
    horizon_years: int
    index_overhead: float  # extra space for indexes and free space, as a fraction of data
    tables: tuple[TableVolume, ...]


@dataclass(frozen=True)
class Study:
    """Everything loaded from a model directory."""

    rules: tuple[Rule, ...] = ()
    hypotheses: tuple[Hypothesis, ...] = ()
    mcds: dict[str, Mcd] = field(default_factory=dict)
    flows: dict[str, FlowDiagram] = field(default_factory=dict)
    volumes: dict[str, VolumeSpec] = field(default_factory=dict)
    mcts: dict[str, Mct] = field(default_factory=dict)
    mots: dict[str, Mot] = field(default_factory=dict)

    @property
    def rule_codes(self) -> set[str]:
        return {r.code for r in self.rules}

    @property
    def hypothesis_codes(self) -> set[str]:
        return {h.code for h in self.hypotheses}
