# L12 — Validation données-traitements

La validation vérifie que le **MCD** (L8), le **MCT** (L10) et le **MOT** (L11) sont cohérents entre
eux. Chaque opération du MCT déclare les objets du MCD qu'elle **crée (C)**, **lit (R)**, **modifie (U)**
ou **supprime (D)** ; l'outil du projet en déduit la matrice et exécute les contrôles à chaque
modification (intégration continue). La matrice complète est dans la
[validation générée](../generated/futur/validation.md), reproduite en annexe.

## 12.1 Contrôles et résultats

| Contrôle | Signification | Résultat |
|---|---|---|
| Chaque entité est créée par une opération | Aucune donnée « orpheline » que le système ne saurait alimenter | ✔ |
| Chaque opération n'accède qu'à des objets du MCD | Toute donnée manipulée est modélisée | ✔ |
| Chaque règle de traitement est prise en compte | Les 10 règles de traitement (énoncé et L6) sont portées par au moins une opération | ✔ |
| Chaque événement interne est produit et utilisé | Aucun maillon manquant dans l'enchaînement des opérations | ✔ |
| Chaque opération de VENTE est réalisée par une phase | Le MOT couvre tout le processus P2 | ✔ |
| Aucune erreur de cohérence | Codes inconnus, postes inconnus, doublons | ✔ |

Ces contrôles ne sont pas déclaratifs : ils sont **exécutés** sur les fichiers du modèle et bloquent
toute modification qui les ferait échouer.

## 12.2 Lecture de la matrice

- **COMMANDE** est créée par OP21, lue par la prospection (historique d'achat), modifiée par la
  validation (OP22), la transmission (OP24) et la livraison (OP25) : son cycle de vie (RG30) est
  entièrement couvert.
- **NOTE_FRAIS** est créée lors de la saisie des visites (OP13), validée en OP14 puis marquée
  remboursée à la clôture de la paie (OP41).
- **Les référentiels** (régions, territoires, vendeurs, catalogue, SMIG) sont créés par une seule
  opération d'administration (OP61), ce qui en fait un point de contrôle unique.
- **Aucune suppression (D)** de données métier : les commandes sont annulées (état) et les prospects
  anonymisés (RG38), ce qui préserve l'historique et les statistiques. Seule la gamme de couleurs
  d'un modèle peut être réduite (PROPOSER_COULEUR).
