"""Process models: MCT (conceptual) and MOT (organisational), their loading and their checks.

=========  ========  ==========================================================
Code       Severity  Meaning
=========  ========  ==========================================================
MCT001     error     duplicate event / operation / process code
MCT002     error     synchronisation or result references an unknown event
MCT003     warning   internal event produced but consumed by no operation
MCT004     error     internal event consumed but produced by no operation
MCT005     warning   external or temporal event that triggers nothing
MCT006     error     operation accesses an unknown entity or association
MCT007     error     unknown business rule
MCT008     warning   entity of the MCD created by no operation
MCT009     warning   processing rule handled by no operation
MOT001     error     phase on an unknown post / unknown operation
MOT002     error     operation of the procedure realised by no phase
=========  ========  ==========================================================
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from .loader import ModelError, _enum, _Node, _read
from .model import Mcd, RuleKind, Study
from .validate import Issue, Severity

CRUD = "CRUD"


class EventKind(StrEnum):
    EXTERNAL = "externe"  # comes from outside the domain
    TEMPORAL = "temporel"  # a date or a period is reached
    INTERNAL = "interne"  # produced by an operation, triggers another one
    RESULT = "resultat"  # produced by an operation, leaves the domain


class Logic(StrEnum):
    AND = "ET"
    OR = "OU"


class Nature(StrEnum):
    MANUAL = "manuel"
    INTERACTIVE = "conversationnel"
    AUTOMATIC = "automatique"


@dataclass(frozen=True)
class Event:
    code: str
    label: str
    kind: EventKind


@dataclass(frozen=True)
class Emission:
    event: str
    when: str


@dataclass(frozen=True)
class Operation:
    code: str
    label: str
    sync: tuple[str, ...]
    logic: Logic
    condition: str
    actions: tuple[str, ...]
    data: tuple[tuple[str, str], ...]  # (entity or association, subset of "CRUD")
    results: tuple[Emission, ...]
    rules: tuple[str, ...]


@dataclass(frozen=True)
class Process:
    code: str
    label: str
    operations: tuple[Operation, ...]


@dataclass(frozen=True)
class Mct:
    name: str
    events: tuple[Event, ...]
    processes: tuple[Process, ...]

    @property
    def operations(self) -> tuple[Operation, ...]:
        return tuple(op for p in self.processes for op in p.operations)

    def event(self, code: str) -> Event | None:
        return next((e for e in self.events if e.code == code), None)


@dataclass(frozen=True)
class Post:
    code: str
    label: str


@dataclass(frozen=True)
class Phase:
    code: str
    label: str
    post: str
    nature: Nature
    moment: str
    operations: tuple[str, ...]
    tasks: tuple[str, ...]
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    branches: tuple[Emission, ...] = ()
    terminal: bool = False
    returns: tuple[Emission, ...] = ()  # loops back to an earlier phase (``event`` holds the phase code)


@dataclass(frozen=True)
class Mot:
    name: str
    process: str
    posts: tuple[Post, ...]
    phases: tuple[Phase, ...]


# --- loading ---------------------------------------------------------------------------------


def _event(n: _Node) -> Event:
    n.only("code", "label", "kind")
    return Event(n.str_("code"), n.str_("label"), _enum(EventKind, n.str_("kind"), n, "kind"))


def _emission(n: _Node) -> Emission:
    n.only("event", "when")
    return Emission(n.str_("event"), n.str_("when", "toujours"))


def _data(n: _Node) -> tuple[tuple[str, str], ...]:
    raw = n.opt("data", {})
    if not isinstance(raw, dict):
        raise ModelError(n.where, "'data' doit associer une entité à des lettres CRUD")
    out = []
    for target, access in raw.items():
        if not isinstance(access, str) or not access or any(c not in CRUD for c in access):
            raise ModelError(n.where, f"accès invalide '{access}' pour {target} (lettres C, R, U, D)")
        out.append((str(target), "".join(c for c in CRUD if c in access)))
    return tuple(out)


def _operation(n: _Node) -> Operation:
    n.only("code", "label", "sync", "logic", "condition", "actions", "data", "results", "rules")
    sync = n.codes("sync")
    if not sync:
        raise ModelError(n.where, "une opération est déclenchée par au moins un événement")
    return Operation(
        code=n.str_("code"),
        label=n.str_("label"),
        sync=sync,
        logic=_enum(Logic, n.str_("logic", "ET"), n, "logic"),
        condition=n.str_("condition", ""),
        actions=n.codes("actions"),
        data=_data(n),
        results=n.items("results", _emission, required=True),
        rules=n.codes("rules"),
    )


def _process(n: _Node) -> Process:
    n.only("code", "label", "operations")
    return Process(n.str_("code"), n.str_("label"), n.items("operations", _operation, required=True))


def load_mct(path: Path) -> Mct:
    n = _read(path)
    n.only("name", "events", "processes")
    return Mct(n.str_("name"), n.items("events", _event, required=True), n.items("processes", _process, required=True))


def _post(n: _Node) -> Post:
    n.only("code", "label")
    return Post(n.str_("code"), n.str_("label"))


def _phase(n: _Node) -> Phase:
    n.only(
        "code",
        "label",
        "post",
        "nature",
        "moment",
        "operations",
        "tasks",
        "inputs",
        "outputs",
        "returns",
        "branches",
        "terminal",
    )
    return Phase(
        code=n.str_("code"),
        label=n.str_("label"),
        post=n.str_("post"),
        nature=_enum(Nature, n.str_("nature"), n, "nature"),
        moment=n.str_("moment"),
        operations=n.codes("operations"),
        tasks=n.codes("tasks"),
        inputs=n.codes("inputs"),
        outputs=n.codes("outputs"),
        branches=n.items("branches", _return),
        terminal=n.bool_("terminal"),
        returns=n.items("returns", _return),
    )


def _return(n: _Node) -> Emission:
    n.only("phase", "when")
    return Emission(n.str_("phase"), n.str_("when"))


def load_mot(path: Path) -> Mot:
    n = _read(path)
    n.only("name", "process", "posts", "phases")
    return Mot(
        n.str_("name"),
        n.str_("process"),
        n.items("posts", _post, required=True),
        n.items("phases", _phase, required=True),
    )


# --- checks ----------------------------------------------------------------------------------


def _err(code: str, where: str, message: str) -> Issue:
    return Issue(code, Severity.ERROR, where, message)


def _warn(code: str, where: str, message: str) -> Issue:
    return Issue(code, Severity.WARNING, where, message)


def validate_mct(mct: Mct, mcd: Mcd | None, study: Study) -> Iterator[Issue]:
    w = mct.name
    codes = [e.code for e in mct.events] + [o.code for o in mct.operations] + [p.code for p in mct.processes]
    for dup, n in Counter(codes).items():
        if n > 1:
            yield _err("MCT001", w, f"code '{dup}' défini plusieurs fois")

    events = {e.code: e for e in mct.events}
    consumed = {code for op in mct.operations for code in op.sync}
    produced = {r.event for op in mct.operations for r in op.results}
    for op in mct.operations:
        where = f"{w} › {op.code}"
        for code in (*op.sync, *(r.event for r in op.results)):
            if code not in events:
                yield _err("MCT002", where, f"événement inconnu '{code}'")
        for code in op.rules:
            if code not in study.rule_codes:
                yield _err("MCT007", where, f"règle de gestion inconnue '{code}'")
        if mcd is not None:
            known = {e.code for e in mcd.entities} | {a.code for a in mcd.associations}
            for target, _ in op.data:
                if target not in known:
                    yield _err("MCT006", where, f"objet du MCD inconnu '{target}'")

    for e in mct.events:
        where = f"{w} › {e.code}"
        if e.kind is EventKind.INTERNAL:
            if e.code in produced and e.code not in consumed:
                yield _warn("MCT003", where, "événement interne produit mais jamais utilisé : le déclarer « resultat »")
            if e.code in consumed and e.code not in produced:
                yield _err("MCT004", where, "événement interne utilisé mais produit par aucune opération")
        elif e.kind in (EventKind.EXTERNAL, EventKind.TEMPORAL) and e.code not in consumed:
            yield _warn("MCT005", where, "événement qui ne déclenche aucune opération")

    if mcd is not None:
        created = {target for op in mct.operations for target, access in op.data if "C" in access}
        for entity in mcd.entities:
            if entity.code not in created:
                yield _warn("MCT008", f"{w} › {entity.code}", "entité créée par aucune opération")
    handled = {r for op in mct.operations for r in op.rules}
    for rule in study.rules:
        if rule.kind is RuleKind.PROCESSING and rule.code not in handled:
            yield _warn("MCT009", rule.code, "règle de traitement prise en compte par aucune opération")


def validate_mot(mot: Mot, mct: Mct) -> Iterator[Issue]:
    posts = {p.code for p in mot.posts}
    operations = {op.code for op in mct.operations}
    for phase in mot.phases:
        where = f"{mot.name} › {phase.code}"
        if phase.post not in posts:
            yield _err("MOT001", where, f"poste inconnu '{phase.post}'")
        for code in phase.operations:
            if code not in operations:
                yield _err("MOT001", where, f"opération inconnue '{code}'")
        for loop in (*phase.returns, *phase.branches):
            if loop.event not in {p.code for p in mot.phases}:
                yield _err("MOT001", where, f"phase de retour inconnue '{loop.event}'")
    process = next((p for p in mct.processes if p.code == mot.process), None)
    if process is None:
        yield _err("MOT001", mot.name, f"processus inconnu '{mot.process}'")
        return
    realised = {code for phase in mot.phases for code in phase.operations}
    for op in process.operations:
        if op.code not in realised:
            yield _err("MOT002", f"{mot.name} › {op.code}", "opération de la procédure réalisée par aucune phase")
