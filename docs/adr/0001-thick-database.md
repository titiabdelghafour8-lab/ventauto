# ADR-0001 — Architecture « thick database » (SmartDB) sur Oracle

- Statut : accepté
- Date : 2026-11-30

## Contexte

L'énoncé impose Oracle Autonomous Database ; APEX y est inclus. Les données (200 000
prospects, ~4 000 commandes/an) et les règles (prix figés, plafonds, paie) sont fortement
relationnelles. Plusieurs interfaces sont envisageables à terme (APEX, mobile, échanges
avec la comptabilité et les constructeurs).

## Décision

La logique métier vit en base, en couches séparées par schéma :

| Schéma | Contenu | Accès |
|---|---|---|
| `VENTAUTO_DATA` | Tables, contraintes, index, séquences | Aucun accès direct hors API |
| `VENTAUTO_API` | Packages PL/SQL (cas d'utilisation, règles), vues de lecture | `EXECUTE` / `SELECT` accordés au schéma APEX |
| `VENTAUTO_APEX` | Schéma d'analyse de l'application APEX | Synonymes vers l'API uniquement |

Les pages APEX n'exécutent aucune requête DML sur les tables : elles appellent l'API.
Les packages sont organisés par contexte métier (référentiel, prospection, visites, commandes,
facturation, après-vente, paie), chacun avec une spécification publique minimale.

## Conséquences

- Les règles sont appliquées quel que soit le client (APEX, REST, batch) et testables
  unitairement (utPLSQL) sans interface.
- L'interface peut être remplacée sans toucher au métier.
- Coût : discipline de découpage des packages et de gestion des privilèges ; compensé par
  l'outillage de migration et la CI.

## Alternatives écartées

- Logique dans les pages APEX : non testable, dupliquée, couplée à l'interface.
- Back-end applicatif séparé (Java/Node) + front SPA : contredit la cible imposée et ajoute
  une couche réseau sans bénéfice à cette volumétrie.
