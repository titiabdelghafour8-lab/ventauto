# L10 — Modèle conceptuel des traitements

Le MCT décrit **ce que fait** le système, indépendamment de qui le fait et avec quels moyens :
des **événements** déclenchent, seuls ou par **synchronisation** (ET / OU, avec une condition),
des **opérations** qui produisent des **résultats** selon des **règles d'émission**. Source :
[`model/futur/mct.yaml`](../../model/futur/mct.yaml) ; description complète générée dans le
[MCT](../generated/futur/mct.md).

**Notation** : événement externe en gris, événement temporel en pointillés, événement interne
(produit par une opération et déclencheur d'une autre) en blanc, résultat sortant en rectangle bleu.
Chaque opération indique sa synchronisation (en haut), son nom, puis ses actions ; les flèches
sortantes portent les règles d'émission.

## 10.1 Processus

| Processus | Opérations | Besoins |
|---|---|---|
| P1 Prospection et visites | OP11 Préparer la prospection hebdomadaire · OP12 Enregistrer un rendez-vous · OP13 Enregistrer une visite et ses frais · OP14 Valider les rapports et les frais | 1, 3 |
| P2 Vente | OP21 Enregistrer la commande · OP22 Valider la commande · OP23 Confirmer au client · OP24 Établir les relevés · OP25 Enregistrer la livraison et facturer | 4, 5, 6, 7 |
| P3 Après-vente | OP31 Planifier les visites après-vente · OP32 Éditer le suivi après-vente | 2 |
| P4 Paie des vendeurs | OP41 Clôturer la paie mensuelle | 8 |
| P5 Pilotage et consultation | OP51 Produire statistiques et consultations | 9, 10 |
| P6 Référentiels et conformité | OP61 Mettre à jour les référentiels · OP62 Anonymiser les prospects inactifs | — |

## 10.2 Diagrammes

![MCT — P1 Prospection et visites](../diagrams/futur-mct-p1.svg)

![MCT — P2 Vente](../diagrams/futur-mct-p2.svg)

![MCT — P3 Après-vente](../diagrams/futur-mct-p3.svg)

![MCT — P4 Paie des vendeurs](../diagrams/futur-mct-p4.svg)

![MCT — P5 Pilotage et consultation](../diagrams/futur-mct-p5.svg)

![MCT — P6 Référentiels et conformité](../diagrams/futur-mct-p6.svg)

## 10.3 Synchronisations remarquables

- **OP14** attend à la fois les rapports saisis (I11) **et** la fin de journée (E04) : la validation
  est quotidienne, pas rapport par rapport.
- **OP24** n'émet de relevés que **le lundi et le jeudi** (E22) **et** s'il existe au moins une
  commande validée non transmise : le rythme bi-hebdomadaire de l'énoncé est conservé.
- **OP41** ne clôture la paie qu'en **fin de mois** (E41) **et** une fois toutes les notes de frais
  du mois validées (I12).
- **OP13** applique le plafond de 750 DH de frais de restaurant par semaine **au moment de la
  saisie** : un dépassement produit un résultat « à corriger » (R14) au lieu d'être découvert lors
  du remboursement.
