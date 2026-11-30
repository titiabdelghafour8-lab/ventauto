# ADR-0002 — Modèle MERISE comme code, source unique de vérité

- Statut : accepté
- Date : 2026-11-30

## Contexte

Les livrables MERISE (MCD, MLD, dictionnaire, flux, MCT/MOT) et l'implémentation doivent
rester cohérents pendant des mois de travail à quatre. Des diagrammes dessinés à la main
divergent rapidement du schéma réel et ne se relisent pas en revue de code.

## Décision

- Le modèle est décrit en YAML dans `model/` (entités, associations, cardinalités,
  contraintes, règles de gestion, hypothèses, flux).
- Un outil Python testé (`tools/merise`) valide les règles de construction MERISE et génère
  les sources DOT des diagrammes et les dictionnaires Markdown dans `docs/generated/`.
- Les fichiers générés sont committés ; la CI échoue s'ils ne correspondent pas au modèle.
- Les images (SVG/PNG) sont rendues par Graphviz en CI et publiées comme artefacts (leur
  rendu dépend de la version de Graphviz, elles ne sont donc pas comparées octet à octet).
- En phase 4, un test vérifie que le catalogue Oracle correspond au MLD dérivé.
- Les migrations SQL restent écrites et revues à la main (générées comme point de départ) :
  une migration appliquée en production n'est jamais régénérée.

## Conséquences

- Une modification du modèle se relit dans un diff et se propage partout en une commande.
- Les incohérences (propriété en double, identifiant manquant, cardinalité invalide,
  règle non rattachée) sont détectées automatiquement.
- Coût : maintenir l'outil ; limité par sa taille réduite et sa couverture de tests.
