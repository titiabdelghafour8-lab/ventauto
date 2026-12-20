# L12 — Validation données-traitements

La [matrice en annexe](../generated/futur/validation.md) croise les opérations du MCT avec les objets du MCD. C indique une création, R une lecture, U une modification et D une suppression. Le MOT attribue les opérations de vente aux postes concernés.

## 12.1 Contrôles et résultats

| Contrôle | Signification | Résultat |
|---|---|---|
| Chaque entité est créée par une opération | Aucune donnée « orpheline » que le système ne saurait alimenter | ✔ |
| Chaque opération n'accède qu'à des objets du MCD | Toute donnée manipulée est modélisée | ✔ |
| Chaque règle de traitement est prise en compte | Les 10 règles de traitement (énoncé et L6) sont portées par au moins une opération | ✔ |
| Chaque événement interne est produit et utilisé | Aucun maillon manquant dans l'enchaînement des opérations | ✔ |
| Chaque opération de VENTE est réalisée par une phase | Le MOT couvre tout le processus P2 | ✔ |
| Références entre modèles | Chaque code d’opération et de poste renvoie à un élément défini une seule fois | ✔ |


## 12.2 Lecture de la matrice

- **COMMANDE** est créée par OP21, lue par la prospection (historique d'achat), modifiée par la
  validation (OP21), la transmission (OP24) et la livraison (OP25) : son cycle de vie (RG30) est
  entièrement couvert.
- **NOTE_FRAIS** est créée lors de la saisie des visites (OP13), validée dans cette même opération puis marquée
  remboursée à la clôture de la paie (OP41).
- **Les référentiels** (régions, territoires, vendeurs, catalogue, SMIG) sont créés par une seule
  opération d'administration (OP61), ce qui en fait un point de contrôle unique.
- **Consultation du fichier.** OP51 rapproche le territoire de la fiche et les territoires du chef (RG38). Si le client se trouve hors du périmètre, la réponse R53 ne contient aucune donnée personnelle.

## 12.3 Contrôles métier sur la procédure VENTE

| Cas examiné | Données et phases concernées | Résultat attendu |
|---|---|---|
| Bon signé avant la clôture hebdomadaire | OP21, PH1 puis OP13 | Le rapport C est ouvert une seule fois. La saisie des frais retrouve le même numéro. |
| Option d’un autre modèle | OP21, PH1 et PH2, CI01 | Retour au vendeur. Le bon ne rejoint aucun relevé. |
| Notification en échec | OP21, PH3, CONFIRMATION | La tentative reste tracée. La commande validée reste admissible en PH4. |
| Relance du lot constructeur | OP24, PH4 et PH5, CI03 | Une commande transmise ne figure pas une seconde fois sur un relevé. |
| Remise reportée | OP25, PH6 et PH7, CI08 | La facture définitive et les échéances attendent la date réelle. |

Ces scénarios vérifient la logique du modèle sur papier. Les essais d’exécution sur la base relèvent de l’étape 2.
