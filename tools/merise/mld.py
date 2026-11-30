"""Derivation of the relational logical model (MLD) from an MCD.

Translation rules (règles de passage) applied:

R1  Each entity becomes a table; its identifier becomes the primary key.
R2  A subtype becomes a table whose primary key is the supertype's key, also a foreign key to it.
R3  Relative identification: the weak entity's key is the strong entity's key (foreign key)
    followed by its own identifier.
R4  A binary association with an ``x,1`` role becomes a foreign key in the table of that entity
    (``1,1`` side preferred). The key is mandatory for ``1,1`` and optional for ``0,1``; it is
    unique when the other side is also ``x,1``.
R5  Any other association (``n,n`` binary or n-ary) becomes a table whose primary key is made of
    the foreign keys of its roles — reduced to the determinant roles when a CIF constraint applies —
    and which carries the association's properties.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from .model import Association, Attribute, AttrType, ConstraintKind, Mcd, Role


class MldError(Exception):
    pass


def attribute_size(a: Attribute) -> int:
    """Conventional logical sizes: characters for texts, packed digits for numbers, 7 bytes for dates."""
    match a.type:
        case AttrType.INTEGER:
            return 4
        case AttrType.DECIMAL:
            return (a.precision or 10) // 2 + 2
        case AttrType.STRING:
            return a.length or 50
        case AttrType.TEXT:
            return 500
        case AttrType.DATE:
            return 7
        case AttrType.BOOLEAN:
            return 1
        case AttrType.ENUM:
            return max(len(v) for v in a.values)


@dataclass(frozen=True)
class Column:
    name: str
    type_label: str
    nullable: bool
    source: str  # attribute code, or "Association → ENTITY" for foreign keys
    attribute: Attribute  # the attribute itself, or the referenced one for a foreign key

    @property
    def size(self) -> int:
        """Logical size in bytes, used for the storage estimate (L9)."""
        return attribute_size(self.attribute)


@dataclass(frozen=True)
class ForeignKey:
    columns: tuple[str, ...]
    table: str
    ref_columns: tuple[str, ...]
    origin: str  # association code, "spécialisation" or "identification relative"


@dataclass
class Table:
    name: str
    origin: str
    columns: list[Column] = field(default_factory=list)
    primary_key: list[str] = field(default_factory=list)
    foreign_keys: list[ForeignKey] = field(default_factory=list)
    unique: list[tuple[str, ...]] = field(default_factory=list)

    def column(self, name: str) -> Column:
        return next(c for c in self.columns if c.name == name)

    def has(self, name: str) -> bool:
        return any(c.name == name for c in self.columns)


@dataclass(frozen=True)
class Mld:
    name: str
    tables: tuple[Table, ...]

    def table(self, name: str) -> Table:
        return next(t for t in self.tables if t.name == name)


def _carrier(a: Association) -> tuple[Role, Role] | None:
    """For a binary association with an ``x,1`` role: (role of the entity receiving the FK, other role)."""
    if a.arity != 2:
        return None
    first, second = a.roles
    functional = [r for r in a.roles if r.card.is_functional]
    if not functional:
        return None
    mandatory = [r for r in functional if r.card.min == 1]
    chosen = (mandatory or functional)[0]
    return (chosen, second if chosen is first else first)


def derive(mcd: Mcd) -> Mld:
    entities = {e.code: e for e in mcd.entities}
    parent_of = {child: s.parent for s in mcd.specializations for child in s.children}
    strong_of: dict[str, tuple[str, str]] = {}  # weak entity -> (strong entity, association)
    for a in mcd.associations:
        for role in a.roles:
            if role.identifying:
                other = next(r for r in a.roles if r is not role)
                strong_of[role.entity] = (other.entity, a.code)

    tables: dict[str, Table] = {}
    resolving: set[str] = set()

    def entity_table(code: str) -> Table:
        if code in tables:
            return tables[code]
        if code in resolving:
            raise MldError(f"dépendance circulaire d'identifiants autour de {code}")
        resolving.add(code)
        entity = entities[code]
        table = Table(code, "entité")
        inherited: tuple[str, str] | None = None
        if code in parent_of:
            inherited = (parent_of[code], "spécialisation")
            table.origin = f"sous-type de {parent_of[code]}"
        elif code in strong_of:
            inherited = strong_of[code]
            table.origin = f"entité identifiée relativement à {strong_of[code][0]}"
        if inherited is not None:
            ref = entity_table(inherited[0])
            for pk in ref.primary_key:
                col = ref.column(pk)
                table.columns.append(Column(pk, col.type_label, False, f"{inherited[1]} → {ref.name}", col.attribute))
                table.primary_key.append(pk)
            origin = "spécialisation" if code in parent_of else inherited[1]
            table.foreign_keys.append(ForeignKey(tuple(ref.primary_key), ref.name, tuple(ref.primary_key), origin))
        for attr in entity.attributes:
            table.columns.append(Column(attr.code, attr.type_label(), attr.optional, attr.code, attr))
            if attr.identifier:
                table.primary_key.append(attr.code)
        resolving.discard(code)
        tables[code] = table
        return table

    for e in mcd.entities:
        entity_table(e.code)

    determinants = {
        a: set(c.entities)
        for c in mcd.constraints
        if c.kind is ConstraintKind.FUNCTIONAL and c.entities
        for a in c.associations
    }

    carriers = {a.code: c for a in mcd.associations if (c := _carrier(a)) and not any(r.identifying for r in a.roles)}
    pair_count = Counter((own.entity, other.entity) for own, other in carriers.values())

    association_tables: list[Table] = []
    for a in mcd.associations:
        if any(r.identifying for r in a.roles):
            continue  # already in the weak entity's key (R3)
        carrier = carriers.get(a.code)
        if carrier is not None:
            own, other = carrier
            table, ref = tables[own.entity], tables[other.entity]
            names = _fk_names(table, ref, a.code, always_suffix=pair_count[(own.entity, other.entity)] > 1)
            for name, pk in zip(names, ref.primary_key, strict=True):
                col = ref.column(pk)
                table.columns.append(
                    Column(name, col.type_label, own.card.min == 0, f"{a.code} → {ref.name}", col.attribute)
                )
            table.foreign_keys.append(ForeignKey(tuple(names), ref.name, tuple(ref.primary_key), a.code))
            if other.card.is_functional:
                table.unique.append(tuple(names))
            continue

        table = Table(a.code, "association")
        key_entities = determinants.get(a.code)
        for role in a.roles:
            ref = tables[role.entity]
            names = _fk_names(table, ref, a.code)
            for name, pk in zip(names, ref.primary_key, strict=True):
                col = ref.column(pk)
                table.columns.append(Column(name, col.type_label, False, f"{a.code} → {ref.name}", col.attribute))
                if key_entities is None or role.entity in key_entities:
                    table.primary_key.append(name)
            table.foreign_keys.append(ForeignKey(tuple(names), ref.name, tuple(ref.primary_key), a.code))
        for attr in a.attributes:
            table.columns.append(Column(attr.code, attr.type_label(), attr.optional, attr.code, attr))
        association_tables.append(table)

    ordered = [tables[e.code] for e in mcd.entities] + association_tables
    return Mld(mcd.name.replace("MCD", "MLD", 1), tuple(ordered))


def _fk_names(table: Table, ref: Table, association: str, *, always_suffix: bool = False) -> list[str]:
    """Foreign key column names: the referenced key, suffixed by the association when ambiguous.

    The suffix is applied when the same table references ``ref`` through several associations
    (``always_suffix``), so that every such key names its role, or when the name is already taken.
    """
    names = []
    for pk in ref.primary_key:
        clash = always_suffix or table.has(pk) or pk in names
        names.append(f"{pk}_{association.lower()}" if clash else pk)
    return names
