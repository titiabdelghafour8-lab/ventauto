# ADR-0004 — Stratégie de tests

- Statut : accepté
- Date : 2026-11-30

| Niveau | Outil | Portée | Seuil |
|---|---|---|---|
| Unitaire outillage | pytest | Outil `merise` | couverture ≥ 90 % |
| Unitaire base | utPLSQL | Chaque procédure publique des packages API | couverture ≥ 90 % |
| Intégration | utPLSQL + conteneur Oracle | Parcours métier complets (visite → commande → relevé → livraison → facture → après-vente → paie) | parcours nominaux et erreurs |
| Conformité | pytest + catalogue Oracle | Schéma réel = MLD dérivé du MCD | bloquant |
| Bout en bout | Playwright | Parcours critiques APEX par rôle | parcours EF-01 à EF-10 |
| Performance | scripts SQL | Volume 200 000 clients, 2 ans d'historique | ENF-09 |

Règle : chaque règle de gestion `RGxx` est citée par au moins un test (vérifié en CI à partir
de P5). Un défaut corrigé est accompagné du test qui le reproduit.
