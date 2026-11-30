# Guide des diagrammes

Un diagramme qui « passe la validation » peut rester illisible. Ce guide fixe comment les diagrammes
du projet sont conçus, mesurés et relus. Il s'applique à tout nouveau diagramme (MCD, MLD, flux, MCT,
MOT) et vaut pour des projets similaires.

## 1. Principes

1. **Un diagramme, un message.** Au-delà de 8 à 10 entités, on découpe en **vues par domaine**
   (organisation, activité, vente…). La figure complète devient une vue d'ensemble, en annexe.
2. **Le placement est décidé par l'auteur, pas par l'algorithme.** Comme dans les outils MERISE
   (Looping, JMerise, Win'Design), chaque entité reçoit une position sur une grille dans le modèle
   (`layout`). Les placements automatiques « par ressorts » produisent des spaghettis au-delà
   d'une poignée d'éléments.
3. **Lignes droites, sous les boîtes.** Pas de courbes ; une ligne ne passe jamais sur une boîte
   qu'elle ne relie pas.
4. **Le centre pour le cœur du domaine, la périphérie pour les référentiels.** Les entités les
   plus reliées (COMMANDE, RAPPORT_VISITE, VENDEUR) au centre ; catalogue, organisation et paie autour.
5. **Pas de notation secondaire sur les vues d'ensemble.** Les contraintes inter-associations
   (inclusion, CIF, valeurs) sont présentées dans un tableau, pas tracées : leurs pointillés
   croisent tout le reste.
6. **Contexte explicite dans les vues.** Une vue montre ses entités, les associations entre elles,
   et seulement les entités de contexte déclarées (`context`), en pointillés gris.
7. **Flux regroupés.** Dans un diagramme des flux, tous les flux d'un même sens entre deux acteurs
   forment une seule flèche portant leurs numéros ; les acteurs externes sont hors du cadre du
   domaine, face aux acteurs avec qui ils échangent.

## 2. Méthode de placement

1. Dessiner d'abord le **squelette** : les 4 à 6 entités les plus reliées, puis leurs voisines.
2. Repérer les **cycles** (ex. COMMANDE → RELEVÉ → CONSTRUCTEUR → MODÈLE → COMMANDE) : les placer
   en **polygone** ; les autres entités du cycle se mettent à l'intérieur ou à l'extérieur, jamais
   à cheval.
3. Laisser les associations se placer seules (milieu des entités ; associations parallèles écartées
   automatiquement). Ne fixer à la main que celles qui gênent.
4. Mesurer (`make quality`), regarder le rendu, corriger ; recommencer jusqu'au vert.
5. Si un croisement est **topologiquement inévitable**, le dire dans `model/qualite.yaml` avec la
   raison, et vérifier qu'aucune vue détaillée n'en hérite.

## 3. Mesures (porte de qualité en CI)

`python -m merise quality docs/generated docs/sources` mesure, sur la géométrie calculée par Graphviz :

| Mesure | Seuil par défaut | Pourquoi |
|---|---|---|
| Taille du texte une fois la figure ajustée à la page A4 | ≥ 7 pt | En dessous, illisible à l'impression |
| Croisements de lignes | 0 | Premier facteur de confusion |
| Lignes passant sur une boîte non reliée | 0 | Fausse lecture des associations |
| Boîtes qui se chevauchent | 0 | Texte masqué |

Les exceptions sont **nominatives et justifiées** dans [`model/qualite.yaml`](../model/qualite.yaml)
(aujourd'hui : les deux MCD complets, figures d'ensemble en annexe). `--details` liste les éléments
en cause.

## 4. Mise en page dans le rapport

- Une figure plus large que haute est **tournée d'un quart de tour** quand elle s'imprime ainsi plus
  grande (lecture en tournant la page vers la droite).
- Une figure est ajustée à la largeur de la page, ou à sa hauteur si elle est plus haute que la page.
- Les versions SVG du dépôt restent la référence numérique (zoom sans perte).

## 5. Relecture humaine

Les mesures ne remplacent pas l'œil. Avant toute fusion modifiant un diagramme :

- [ ] le rendu PNG a été **regardé** (pas seulement généré) ;
- [ ] chaque vue se comprend sans légende orale ;
- [ ] les libellés et cardinalités sont lisibles et proches de ce qu'ils qualifient ;
- [ ] le PDF du rapport a été parcouru aux pages concernées.

Cette liste figure dans le modèle de Pull Request.
