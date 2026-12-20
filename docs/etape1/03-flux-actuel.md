# L3 — Diagramme des flux de la situation actuelle

Le client et le constructeur sont les deux partenaires externes. Dans le circuit détaillé, le cadre en pointillés les sépare des services internes. Le [tableau des flux](../generated/actuel/flux.md) précise pour chaque échange l’émetteur, le destinataire, le support et la fréquence.

**Vue du domaine.** Les rectangles représentent les partenaires externes. Les flèches indiquent le sens des échanges et reprennent les numéros du circuit détaillé. Le traitement des demandes d’essai et de documentation reste hors périmètre.

![DFD de contexte — flux actuels](../diagrams/dfd-actuel.svg)

**Circuit interne.** La vue suivante décompose le domaine par poste. Les échanges internes servent à décrire l’organisation et ne constituent pas tous des événements du MCT.

![Diagramme des flux — situation actuelle](../diagrams/actuel-flux.svg)

## 3.1 Lecture par processus

| Processus | Flux | Description |
|---|---|---|
| Prospection | 1 → 2 → 3 | Le chef remet la liste hebdomadaire ; le vendeur prend rendez-vous ou visite ; le client répond. |
| Prise de commande | 4, 5, 6 | Le bon signé est remis au client ; rapport et bon remontent au chef. |
| Traitement des commandes | 7 → 8 → 9 → 10 | Commandes vérifiées au service vente ; relevé bi-hebdomadaire au constructeur ; expédition ; livraison et facture. |
| Frais et paie | 11 → 12 → 13 | Notes de frais hebdomadaires vérifiées par le chef, transmises avec les bons à la comptabilité ; paie mensuelle. |
| Après-vente | 14 → 15 → 16 → 17 | Liste mensuelle des visites ; visite ; rapport ; état mensuel de suivi. |
| Pilotage | 18 | État des commandes par période (doc. 3). |

Les encaissements (acompte à la commande, solde à la livraison) relèvent de la trésorerie,
exclue du domaine ([L1](01-champ-etude.md)) : ils ne figurent pas sur le diagramme.

## 3.2 Observations

- Le **chef de territoire est le nœud central** du système : 9 des 18 flux le traversent
  (1, 5, 6, 7, 11, 12, 14, 16, 17), ce que confirme la charge calculée au
  [livrable L2](02-activite-structure.md) (≈ 135 rapports par jour et par chef).
- Les flux 5 et 6 (puis 11) transportent **les mêmes informations en plusieurs exemplaires** ;
  les flux 7 et 12 recopient une partie des bons de commande.
- Aucun flux ne **confirme la commande au client** entre la signature (4) et la livraison (10) :
  le besoin 5 de l'énoncé y répond.
- Le flux 18 suppose une **consolidation manuelle** des bons par territoire, modèle et vendeur.
