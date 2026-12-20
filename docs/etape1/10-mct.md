# L10 — Modèle conceptuel des traitements

Le MCT décrit ce qui déclenche chaque opération et ce qu’elle produit. Les ellipses représentent les événements et les résultats. Un contour discontinu indique une échéance. Une synchronisation ET exige toutes les entrées. Chaque flèche sort de la case qui indique sa condition d’émission.

Les graphes d’ordonnancement et le [détail des actions](../generated/futur/mct.md) figurent en annexe.

## 10.1 Processus

| Processus | Opérations | Besoins |
|---|---|---|
| P1 Prospection et visites | OP11 Préparer les listes · OP12 Enregistrer un rendez-vous · OP13 Traiter les visites et les frais | 1, 3 |
| P2 Vente | OP21 Traiter la commande ferme · OP24 Établir les relevés · OP25 Enregistrer la livraison et facturer | 4, 5, 6, 7 |
| P3 Après-vente | OP31 Planifier les visites après-vente · OP32 Éditer le suivi après-vente | 2 |
| P4 Paie des vendeurs | OP41 Clôturer la paie mensuelle | 8 |
| P5 Pilotage et consultation | OP51 Consulter une fiche · OP52 Établir les statistiques | 9, 10 |
| P6 Référentiels | OP61 Mettre à jour les territoires, les vendeurs, les clients, le catalogue et les barèmes | Appui aux processus |

Les processus P1 à P4 décrivent le cycle commercial et sa clôture. P5 et P6 sont des services de consultation et de gestion des référentiels. Dans ces deux vues, une demande externe au processus peut venir d’un service interne à Ventauto. Le DFD de contexte conserve les deux seuls partenaires externes du domaine.

## 10.2 Diagrammes

![MCT — P1 Prospection et visites](../diagrams/futur-mct-p1.svg)

![MCT — P2 Vente](../diagrams/futur-mct-p2.svg)

![MCT — P3 Après-vente](../diagrams/futur-mct-p3.svg)

![MCT — P4 Paie des vendeurs](../diagrams/futur-mct-p4.svg)

![MCT — P5 Pilotage et consultation](../diagrams/futur-mct-p5.svg)

![MCT — P6 Gestion des référentiels](../diagrams/futur-mct-p6.svg)

## 10.3 Synchronisations remarquables

- **OP13** rapproche les visites effectuées et la clôture hebdomadaire. Un bon signé pendant la semaine reste immédiatement disponible en OP21.
- **OP21** réunit la prise de commande, le contrôle et la confirmation. Le passage du vendeur au chef relève de l’organisation. Il ne crée pas d’attente externe dans le MCT.
- **OP24** attend à la fois une commande validée et l’échéance du relevé. Seuls les bons non transmis et non annulés sont retenus. L’échec d’une notification client ne modifie pas cette sélection.
- **OP41** exploite le résultat I12 de P1 à la clôture mensuelle. Une note en anomalie suspend la clôture. En l’absence de frais, le contrôle hebdomadaire constate un dossier sans dépense.
- **OP31 et OP32** lisent le même historique au début du mois. L’une prépare les visites à venir et l’autre analyse le mois écoulé. Aucune ne modifie les rapports lus par l’autre.
