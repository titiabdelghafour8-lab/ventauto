# Feuille de route — phases du projet

Chaque phase se termine par une **Definition of Done** vérifiable : CI verte, revue par PR,
documentation générée à jour, livrables cochés. Les numéros `L1…L16` renvoient aux livrables
de l'énoncé (« Travail demandé »).

| Phase | Titre | Livrables énoncé | Cible |
|---|---|---|---|
| **P1** | Fondations & recueil | L1–L5 | 05/12/2026 |
| **P2** | Conception globale | L6–L12 | 10/12/2026 |
| **P3** | Étude détaillée & rapport Étape 1 | L13–L16 + rapport + présentation | **15/12/2026** |
| P4 | Socle base de données | Étape 2 | janv. 2027 |
| P5 | Noyau métier PL/SQL | Étape 2 | janv.–fév. 2027 |
| P6 | Application APEX | Étape 2 | fév. 2027 |
| P7 | Éditions, automatisation, statistiques | Étape 2 | fév.–mars 2027 |
| P8 | Sécurité, conformité, performance | Étape 2 | mars 2027 |
| P9 | Déploiement Oracle Cloud (CD) | Étape 2 | mars 2027 |
| P10 | Soutenance | Étape 2 | fin de semestre |

---

## P1 — Fondations & recueil

**Objectif** : dépôt outillé, chaîne « modèle → diagrammes → documentation » testée, et
livrables de recueil de la situation actuelle.

- Spécifications, feuille de route, ADR, conventions d'équipe.
- Outil `merise` (Python) : chargement YAML, validation des règles MERISE, rendu Graphviz
  (MCD, diagramme des flux), dictionnaire des données ; tests unitaires.
- CI GitHub Actions : lint (ruff), typage (mypy), tests (pytest), validation du modèle,
  vérification que la documentation générée est à jour, rendu SVG en artefact.
- L1 champ de l'étude · L2 activité & structure (volumétrie) · L3 diagramme des flux actuel ·
  L4 MCD actuel + hypothèses justifiées · L5 synthèse et bilan.
- Générateur du rapport Word (`report`) ; revue de phase ([revue P1](revues/2026-11-30-revue-P1.md)).

**DoD** : `make check` vert en local et en CI ; modèle actuel sans erreur de validation ;
chaque règle de gestion de l'énoncé recensée et rattachée au modèle.

## P2 — Conception globale

- L6 choix d'orientation (organisationnels, gestion, techniques) avec justification de
  chaque changement d'organisation.
- L7 nouveau diagramme des flux.
- L8 MCD actualisé ; **dérivation automatique du MLD** par les règles de passage (outil testé).
- L9 récapitulatif des volumes calculé depuis le MLD (tailles de lignes × occurrences).
- L10 MCT (événements, opérations, règles d'émission, résultats).
- L11 MOT de la procédure VENTE.
- L12 validation données-traitements : matrice générée MCD × MCT × MOT, contrôlée en CI.

## P3 — Étude détaillée & rapport Étape 1

- L13–L16 : descriptions exhaustives (MCD, MLD avec PK/FK, MCT, MOT VENTE).
- Rapport Étape 1 (Word) : assemblé automatiquement dès P1 ([ADR-0005](adr/0005-rapport-genere.md)) et
  enrichi à chaque phase ; finalisation (gabarit, relecture) et présentation.
- Revue croisée par l'équipe ; tag `etape1-v1.0`.

## P4 — Socle base de données

- Schémas `VENTAUTO_DATA` / `VENTAUTO_API` / `VENTAUTO_APEX` et privilèges minimaux.
- Migrations versionnées (SQLcl Projects / Liquibase) générées depuis le MLD puis revues.
- Colonnes d'audit, séquences, contraintes, index.
- utPLSQL installé ; CI avec conteneur Oracle Free ; test de conformité schéma ↔ MLD.

## P5 — Noyau métier PL/SQL (TDD)

Packages par contexte : référentiel, prospection (scoring explicable), visites & frais
(plafond 750 DH), commandes (configurateur, prix figés, calculs), constructeurs
(relevés, livraisons), facturation (séquence légale, avoirs), après-vente (échéances),
paie (paramètres datés, clôture). Chaque règle de gestion ↔ au moins un test.

## P6 — Application APEX

Pages par rôle, authentification, schémas d'autorisation, filtrage par territoire en base,
interface mobile pour les vendeurs, accessibilité. Export APEX scindé et versionné.

## P7 — Éditions, automatisation, statistiques

Éditions PDF (docs 1 à 6 modernisés), courriels de confirmation, tâches planifiées
(listes hebdo/mensuelles, relevés bi-hebdomadaires, paie), tableaux de bord (EF-09).

## P8 — Sécurité, conformité, performance

Loi 09-08 (consentement, conservation, purge), journal d'audit, jeux de données de volume
(200 000 clients, 2 ans d'historique), tests de charge, tests de bout en bout (Playwright).

## P9 — Déploiement Oracle Cloud

Autonomous Database, environnements, pipeline de déploiement par tag, procédure de reprise,
runbook d'exploitation.

## P10 — Soutenance

Rapport final, présentation, scénario de démonstration et données de démo, répétition.

---

## Organisation de l'équipe

Quatre membres, une branche de travail chacun (`dev/<membre>`). Voir
[CONTRIBUTING.md](../CONTRIBUTING.md). Proposition de responsabilités principales
(chacun relit le travail d'un autre) :

| Membre | Responsabilité principale |
|---|---|
| Membre 1 | Modèle de données (MCD/MLD), schéma et migrations |
| Membre 2 | Traitements (MCT/MOT), packages métier et tests |
| Membre 3 | Application APEX, éditions et expérience utilisateur |
| Membre 4 | Rapport, présentation, qualité (CI, revue, conformité) |
