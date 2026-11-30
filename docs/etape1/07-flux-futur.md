# L7 — Nouveau diagramme des flux

Les acteurs et leurs responsabilités sont inchangés (choix d'orientation L6) ; ce qui change est
la **nature des flux** : les documents papier en plusieurs exemplaires deviennent des saisies uniques
dans le système, consultées ou validées en ligne par l'acteur suivant. Le tableau complet des flux
(émetteur, récepteur, support, fréquence) est généré depuis
[`model/futur/flux.yaml`](../../model/futur/flux.yaml) dans le [tableau des flux futurs](../generated/futur/flux.md).

![Diagramme des flux — solution future](../diagrams/futur-flux.svg)

## 7.1 Évolutions par rapport à la situation actuelle

| Processus | Situation actuelle (L3) | Solution future | Choix |
|---|---|---|---|
| Prospection | Liste établie à la main (flux 1) | Liste issue d'une présélection assistée par score (flux 1) | O-3 |
| Visites et frais | Rapport en 2 exemplaires + notes de frais hebdomadaires papier (flux 5, 11) | Rapport et frais saisis une fois par le vendeur, validés par le chef (flux 5) ; retour pour correction (flux 7) | O-1 |
| Commandes | Bon en 3 exemplaires, recopie vers le service vente (flux 6, 7) | Commande saisie en temps réel (flux 6), validée et transmise automatiquement (flux 8) | O-2 |
| Confirmation | Aucune | Confirmation au client à la validation (flux 9) | O-6 |
| Paie | Notes de frais et bons transmis chaque semaine, recalcul par la comptabilité (flux 12, 13) | Clôture mensuelle unique : bulletins et export (flux 13) | O-5 |
| Après-vente | Liste établie à la main | Liste des échéances et des retards calculée (flux 15) | G-10 |
| Pilotage | État des commandes consolidé à la main (flux 18) | Tableaux de bord hebdomadaires et mensuels (flux 19) | — |

## 7.2 Bilan

- 19 flux contre 18, mais **plus aucun flux papier en plusieurs exemplaires** : chaque information
  est saisie une fois, à la source.
- Deux flux nouveaux répondent à des faiblesses du bilan : la **correction** (flux 7, contrôle
  conservé) et la **confirmation au client** (flux 9, F6).
- Les flux 5, 6, 8 et 17 passent du rythme du papier (quotidien, hebdomadaire) au **temps réel**.
