"""Structural checks of MERISE models.

Every check yields :class:`Issue` objects with a stable code so that the CI
output, the tests and the documentation can refer to them.

=========  ========  ==========================================================
Code       Severity  Meaning
=========  ========  ==========================================================
MCD001     error     duplicate entity/association code
MCD002     error     property used twice in the MCD (a property appears once)
MCD003     error     entity without identifier
MCD004     error     subtype declares its own identifier (it inherits it)
MCD005     error     identifier property declared optional
MCD006     error     role references an unknown entity
MCD007     error     association with fewer than two roles
MCD008     error     binary association carrying properties with an ``x,1`` role
MCD009     error     relative identification on a role other than ``1,1``
MCD010     warning   entity linked to nothing
MCD011     error     specialisation references an unknown entity
MCD012     error     entity is a subtype in several specialisations / cycle
MCD013     error     constraint references an unknown association or entity
MCD014     error     unknown business rule or hypothesis reference
MCD015     error     identifier declared on an association property
MCD016     warning   incomplete type (string without length, decimal without precision)
MCD017     warning   ``1,1``-``1,1`` binary association (consider merging entities)
MCD018     error     view references an unknown entity / duplicate view code
MCD019     warning   views are defined but an entity belongs to none of them
LAY001     error     layout given but an entity / actor has no position
LAY002     error     layout position for an unknown element
LAY003     error     two elements at the same position
FLX001     error     duplicate actor code
FLX002     error     flow references an unknown actor
FLX003     error     flow between two external actors (outside the domain)
FLX004     error     duplicate flow number
FLX005     warning   flow numbers are not 1..n
FLX006     warning   actor without any flow
FLX007     error     flow from an actor to itself
VOL001     error     volumes declared for a view whose MCD derives no MLD
VOL002     error     MLD table without volume / volume for an unknown table
STU001     error     duplicate business rule or hypothesis code
STU002     warning   data rule referenced by no MCD
=========  ========  ==========================================================
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from enum import StrEnum

from .mld import derive
from .model import ActorKind, Attribute, AttrType, FlowDiagram, Layout, Mcd, RuleKind, Study
from .volumes import missing_and_unknown


class Severity(StrEnum):
    ERROR = "erreur"
    WARNING = "avertissement"


@dataclass(frozen=True)
class Issue:
    code: str
    severity: Severity
    where: str
    message: str

    def __str__(self) -> str:
        return f"[{self.code}] {self.severity.value} — {self.where} : {self.message}"


def _err(code: str, where: str, message: str) -> Issue:
    return Issue(code, Severity.ERROR, where, message)


def _warn(code: str, where: str, message: str) -> Issue:
    return Issue(code, Severity.WARNING, where, message)


def _duplicates(codes: Iterable[str]) -> list[str]:
    return sorted(c for c, n in Counter(codes).items() if n > 1)


def validate_mcd(mcd: Mcd, *, rules: set[str], hypotheses: set[str]) -> list[Issue]:
    return list(_check_mcd(mcd, rules, hypotheses))


def _check_mcd(mcd: Mcd, rules: set[str], hypotheses: set[str]) -> Iterator[Issue]:
    w = mcd.name
    entity_codes = {e.code for e in mcd.entities}
    assoc_codes = {a.code for a in mcd.associations}

    for dup in _duplicates([*(e.code for e in mcd.entities), *(a.code for a in mcd.associations)]):
        yield _err("MCD001", w, f"code '{dup}' défini plusieurs fois")

    owners: dict[str, list[str]] = {}
    carriers: list[tuple[str, tuple[Attribute, ...]]] = [(e.code, e.attributes) for e in mcd.entities]
    carriers += [(a.code, a.attributes) for a in mcd.associations]
    for owner, attributes in carriers:
        for attr in attributes:
            owners.setdefault(attr.code, []).append(owner)
    for prop, objs in sorted(owners.items()):
        if len(objs) > 1:
            yield _err("MCD002", w, f"propriété '{prop}' présente dans {', '.join(objs)}")

    yield from _check_specializations(mcd, entity_codes)
    subtypes = {c for s in mcd.specializations for c in s.children}

    for e in mcd.entities:
        where = f"{w} › {e.code}"
        if e.code in subtypes:
            if e.identifier:
                yield _err("MCD004", where, "un sous-type hérite de l'identifiant de son sur-type")
        elif not e.identifier:
            yield _err("MCD003", where, "aucun identifiant")
        for attr in e.attributes:
            if attr.identifier and attr.optional:
                yield _err("MCD005", where, f"identifiant '{attr.code}' déclaré facultatif")
        yield from _check_types(where, e.attributes)
        yield from _check_refs(where, e.rules, e.hypotheses, rules, hypotheses)

    linked: set[str] = set()
    for a in mcd.associations:
        where = f"{w} › {a.code}"
        if a.arity < 2:
            yield _err("MCD007", where, "une association relie au moins deux rôles")
        for role in a.roles:
            linked.add(role.entity)
            if role.entity not in entity_codes:
                yield _err("MCD006", where, f"entité inconnue '{role.entity}'")
            if role.identifying and not (role.card.min == 1 and role.card.max == 1):
                yield _err("MCD009", where, f"identification relative de {role.entity} exige 1,1 (trouvé {role.card})")
        functional = [r for r in a.roles if r.card.is_functional]
        if a.attributes and a.arity == 2 and functional:
            yield _err(
                "MCD008",
                where,
                f"propriétés portées par une association avec un rôle {functional[0].card} : "
                f"les placer dans l'entité {functional[0].entity}",
            )
        if a.arity == 2 and all(r.card.min == 1 and r.card.max == 1 for r in a.roles):
            yield _warn("MCD017", where, "association 1,1 — 1,1 : envisager de fusionner les entités")
        for attr in a.attributes:
            if attr.identifier:
                yield _err("MCD015", where, f"'{attr.code}' : une association n'a pas d'identifiant propre")
        yield from _check_types(where, a.attributes)
        yield from _check_refs(where, a.rules, a.hypotheses, rules, hypotheses)

    in_spec = subtypes | {s.parent for s in mcd.specializations}
    for e in mcd.entities:
        if e.code not in linked and e.code not in in_spec:
            yield _warn("MCD010", f"{w} › {e.code}", "entité reliée à aucune association")

    for c in mcd.constraints:
        where = f"{w} › {c.code}"
        for code in c.associations:
            if code not in assoc_codes:
                yield _err("MCD013", where, f"association inconnue '{code}'")
        for code in c.entities:
            if code not in entity_codes:
                yield _err("MCD013", where, f"entité inconnue '{code}'")
        yield from _check_refs(where, c.rules, (), rules, hypotheses)

    for s in mcd.specializations:
        yield from _check_refs(f"{w} › spécialisation {s.parent}", s.rules, (), rules, hypotheses)
    yield from _check_views(mcd, entity_codes)
    if mcd.layout is not None:
        yield from _check_layout(w, mcd.layout, entity_codes, entity_codes | assoc_codes)
    for d in mcd.calculated:
        yield from _check_refs(f"{w} › {d.code}", d.rules, (), rules, hypotheses)


def _check_layout(where: str, layout: Layout, required: set[str], known: set[str]) -> Iterator[Issue]:
    for code in sorted(required - set(layout.positions)):
        yield _err("LAY001", f"{where} › {code}", "aucune position dans le plan du diagramme")
    for code in sorted(set(layout.positions) - known):
        yield _err("LAY002", f"{where} › {code}", "position d'un élément inconnu")
    for xy, n in Counter(layout.positions.values()).items():
        if n > 1:
            yield _err("LAY003", where, f"plusieurs éléments à la position {xy}")


def _check_views(mcd: Mcd, entity_codes: set[str]) -> Iterator[Issue]:
    if not mcd.views:
        return
    for dup in _duplicates(v.code for v in mcd.views):
        yield _err("MCD018", mcd.name, f"vue '{dup}' définie plusieurs fois")
    covered: set[str] = set()
    for view in mcd.views:
        covered.update(view.entities)
        for code in (*view.entities, *view.context):
            if code not in entity_codes:
                yield _err("MCD018", f"{mcd.name} › vue {view.code}", f"entité inconnue '{code}'")
        known = entity_codes | {a.code for a in mcd.associations}
        for code in sorted(set(view.positions) - known):
            yield _err("LAY002", f"{mcd.name} › vue {view.code}", f"position d'un élément inconnu '{code}'")
    for code in sorted(entity_codes - covered):
        yield _warn("MCD019", f"{mcd.name} › {code}", "entité absente de toutes les vues")


def _check_specializations(mcd: Mcd, entity_codes: set[str]) -> Iterator[Issue]:
    parent_of: dict[str, str] = {}
    for s in mcd.specializations:
        where = f"{mcd.name} › spécialisation {s.parent}"
        for code in (s.parent, *s.children):
            if code not in entity_codes:
                yield _err("MCD011", where, f"entité inconnue '{code}'")
        for child in s.children:
            if child in parent_of:
                yield _err("MCD012", where, f"'{child}' est déjà sous-type de '{parent_of[child]}'")
            parent_of[child] = s.parent
    for start in parent_of:
        seen = {start}
        node = parent_of.get(start)
        while node is not None:
            if node in seen:
                yield _err("MCD012", mcd.name, f"cycle de spécialisation passant par '{start}'")
                break
            seen.add(node)
            node = parent_of.get(node)


def _check_types(where: str, attributes: Iterable[Attribute]) -> Iterator[Issue]:
    for attr in attributes:
        if attr.type is AttrType.STRING and not attr.length:
            yield _warn("MCD016", where, f"'{attr.code}' : longueur non précisée")
        if attr.type is AttrType.DECIMAL and not attr.precision:
            yield _warn("MCD016", where, f"'{attr.code}' : précision non précisée")


def _check_refs(
    where: str,
    rule_refs: Iterable[str],
    hyp_refs: Iterable[str],
    rules: set[str],
    hypotheses: set[str],
) -> Iterator[Issue]:
    for code in rule_refs:
        if code not in rules:
            yield _err("MCD014", where, f"règle de gestion inconnue '{code}'")
    for code in hyp_refs:
        if code not in hypotheses:
            yield _err("MCD014", where, f"hypothèse inconnue '{code}'")


def validate_flows(diagram: FlowDiagram) -> list[Issue]:
    return list(_check_flows(diagram))


def _check_flows(d: FlowDiagram) -> Iterator[Issue]:
    w = d.name
    actors = {a.code: a for a in d.actors}
    for dup in _duplicates(a.code for a in d.actors):
        yield _err("FLX001", w, f"acteur '{dup}' défini plusieurs fois")
    for dup in _duplicates(str(f.num) for f in d.flows):
        yield _err("FLX004", w, f"flux n°{dup} défini plusieurs fois")
    nums = sorted(f.num for f in d.flows)
    if nums != list(range(1, len(nums) + 1)):
        yield _warn("FLX005", w, "les flux ne sont pas numérotés de 1 à n sans trou")

    used: set[str] = set()
    for f in d.flows:
        where = f"{w} › flux {f.num}"
        for end in (f.source, f.target):
            used.add(end)
            if end not in actors:
                yield _err("FLX002", where, f"acteur inconnu '{end}'")
        if f.source == f.target:
            yield _err("FLX007", where, "un flux relie deux acteurs distincts")
        src, dst = actors.get(f.source), actors.get(f.target)
        if src and dst and src.kind is ActorKind.EXTERNAL and dst.kind is ActorKind.EXTERNAL:
            yield _err("FLX003", where, "flux entre acteurs externes : hors du domaine étudié")
    for code in actors:
        if code not in used:
            yield _warn("FLX006", f"{w} › {code}", "acteur sans flux")
    if d.layout is not None:
        yield from _check_layout(w, d.layout, set(actors), set(actors))


def validate_study(study: Study) -> list[Issue]:
    issues: list[Issue] = []
    for dup in _duplicates(r.code for r in study.rules):
        issues.append(_err("STU001", "regles.yaml", f"règle '{dup}' définie plusieurs fois"))
    for dup in _duplicates(h.code for h in study.hypotheses):
        issues.append(_err("STU001", "hypotheses.yaml", f"hypothèse '{dup}' définie plusieurs fois"))

    referenced: set[str] = set()
    for mcd in study.mcds.values():
        issues += validate_mcd(mcd, rules=study.rule_codes, hypotheses=study.hypothesis_codes)
        referenced |= rules_referenced(mcd)
    for diagram in study.flows.values():
        issues += validate_flows(diagram)
    issues += _check_volumes(study)
    issues += _check_treatments(study)

    if study.mcds:
        for rule in study.rules:
            if rule.kind is RuleKind.DATA and rule.code not in referenced:
                issues.append(_warn("STU002", rule.code, "règle portant sur les données non rattachée au MCD"))
    return issues


def _check_treatments(study: Study) -> list[Issue]:
    from .treatments import validate_mct, validate_mot

    issues: list[Issue] = []
    for view, mct in study.mcts.items():
        issues += validate_mct(mct, study.mcds.get(view), study)
    for view, mot in study.mots.items():
        if view in study.mcts:
            issues += validate_mot(mot, study.mcts[view])
        else:
            issues.append(_err("MOT001", f"{view}/mot.yaml", "aucun MCT dans cette vue"))
    return issues


def _check_volumes(study: Study) -> list[Issue]:
    issues: list[Issue] = []
    for view, spec in study.volumes.items():
        mcd = study.mcds.get(view)
        if mcd is None or not mcd.mld:
            issues.append(_err("VOL001", f"{view}/volumes.yaml", "aucun MCD avec `mld: true` dans cette vue"))
            continue
        if has_errors(validate_mcd(mcd, rules=study.rule_codes, hypotheses=study.hypothesis_codes)):
            continue  # the MLD cannot be derived from an invalid MCD
        missing, unknown = missing_and_unknown(derive(mcd), spec)
        issues += [_err("VOL002", f"{view}/volumes.yaml", f"table sans volume : {t}") for t in missing]
        issues += [_err("VOL002", f"{view}/volumes.yaml", f"table inconnue : {t}") for t in unknown]
    return issues


def rules_referenced(mcd: Mcd) -> set[str]:
    """All business-rule codes an MCD accounts for."""
    return {rule for _, rule in mcd.rule_references()}


def has_errors(issues: Iterable[Issue]) -> bool:
    return any(i.severity is Severity.ERROR for i in issues)
