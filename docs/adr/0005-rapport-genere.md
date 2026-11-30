# ADR-0005 — Rapport Word généré depuis les sources du dépôt

- Statut : accepté
- Date : 2026-11-30

## Contexte

Le rapport de l'Étape 1 doit être remis au format document (Word/PDF). Rédiger le rapport à part,
dans un traitement de texte, dupliquerait le contenu des livrables et divergerait du modèle à chaque
correction. Les livrables sont rédigés en Markdown (lisibles sur GitHub, relus en Pull Request).

## Décision

- Le rapport est **assemblé** à partir d'un manifeste (`report/etape1.yaml`) qui liste les chapitres
  (livrables) et les annexes (documents générés par `merise`).
- L'outil `report` (Python, testé) normalise le Markdown pour un document autonome : liens entre
  fichiers remplacés par leur texte, diagrammes SVG remplacés par leur rendu PNG, annexes rétrogradées
  d'un niveau de titre, sauts de page entre chapitres.
- **Pandoc** convertit en DOCX (table des matières, styles Word sémantiques) ; **python-docx** applique
  la finition (page de garde, bordures et en-têtes de tableaux, marges A4, police).
- Le DOCX est un **produit de construction** : non versionné, construit localement (`make report`) et en
  CI (artefact `rapport-etape1`).
- Un test vérifie que chaque livrable rédigé figure dans le manifeste.

## Conséquences

- Une correction dans un livrable ou dans le modèle se répercute dans le rapport à la construction
  suivante, sans copier-coller.
- La mise en forme fine (gabarit de l'école) passera par un document de référence Pandoc
  (`--reference-doc`) si un gabarit est fourni.
- Dépendance à Pandoc et Graphviz, installés en CI et documentés pour le poste de travail.
