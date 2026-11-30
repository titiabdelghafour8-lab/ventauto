<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# Validation données-traitements

Matrice des accès des opérations du MCT aux objets du MCD futur (C créer, R lire, U modifier, D supprimer). Une ligne sans **C** signale un objet que rien ne crée ; une colonne vide, une opération sans donnée.

| Objet | OP11 | OP12 | OP13 | OP14 | OP21 | OP22 | OP23 | OP24 | OP25 | OP31 | OP32 | OP41 | OP51 | OP61 | OP62 | Créé |
|---------------------|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
| `REGION` |  |  |  |  |  |  |  |  |  |  |  |  |  | CU |  | ✔ |
| `TERRITOIRE` |  |  |  |  |  |  |  |  |  |  |  |  | R | CU |  | ✔ |
| `CHEF_TERRITOIRE` |  |  |  |  |  |  |  |  |  |  |  |  |  | CU |  | ✔ |
| `VENDEUR` |  | R |  |  |  |  |  |  |  |  |  | R | R | CU |  | ✔ |
| `VENDEUR_SALARIE` |  |  |  |  |  |  |  |  |  |  |  | R |  | CU |  | ✔ |
| `VENDEUR_INDEPENDANT` |  |  |  |  |  |  |  |  |  |  |  |  |  | CU |  | ✔ |
| `AFFECTATION` | R |  |  |  |  |  |  |  |  |  |  |  |  | CU |  | ✔ |
| `CLIENT_PROSPECT` | R | R | CU | R |  |  | R |  |  | R |  |  | R | C | RU | ✔ |
| `SEMAINE` | C |  | CR |  |  |  |  |  |  |  |  |  |  |  |  | ✔ |
| `RENDEZ_VOUS` |  | C | R |  |  |  |  |  |  |  |  |  |  |  |  | ✔ |
| `RAPPORT_VISITE` | R |  | C | U | R |  |  |  |  | R | R |  | R |  | R | ✔ |
| `NOTE_FRAIS` |  |  | CU | U |  |  |  |  |  |  |  | RU |  |  |  | ✔ |
| `LIGNE_FRAIS` |  |  | C | R |  |  |  |  |  |  |  | R |  |  |  | ✔ |
| `CONSTRUCTEUR` |  |  |  |  |  |  |  | R |  |  |  |  |  | CU |  | ✔ |
| `MODELE` |  |  |  |  | R |  |  | R |  |  |  |  | R | CU |  | ✔ |
| `OPTION` |  |  |  |  | R |  |  |  |  |  |  |  |  | CU |  | ✔ |
| `COULEUR` |  |  |  |  | R |  |  |  |  |  |  |  |  | CU |  | ✔ |
| `COMMANDE` | R |  | R |  | C | RU | R | RU | RU | R | R | R | R |  |  | ✔ |
| `CONFIRMATION` |  |  |  |  |  |  | C |  |  |  |  |  |  |  |  | ✔ |
| `RELEVE_COMMANDES` |  |  |  |  |  |  |  | C |  |  |  |  |  |  |  | ✔ |
| `FACTURE` |  |  |  |  |  |  |  |  | C |  |  |  |  |  |  | ✔ |
| `SMIG` |  |  |  |  |  |  |  |  |  |  |  | R |  | C |  | ✔ |
| `BULLETIN_PAIE` |  |  |  |  |  |  |  |  |  |  |  | C |  |  |  | ✔ |
| `PROGRAMMER` | C |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ✔ |
| `PROPOSER_COULEUR` |  |  |  |  | R |  |  |  |  |  |  |  |  | CD |  | ✔ |
| `COMPORTER` |  |  |  |  | C | R |  |  | R |  |  |  |  |  |  | ✔ |

## Contrôles

| Contrôle | Résultat |
|----------------------------------------|--------|
| Chaque entité du MCD est créée par une opération | ✔ |
| Chaque opération n'accède qu'à des objets du MCD | ✔ |
| Chaque règle de traitement est prise en compte (10 règles) | ✔ |
| Chaque événement interne est produit et utilisé | ✔ |
| Chaque opération de la procédure VENTE est réalisée par une phase du MOT | ✔ |
| Aucune erreur de cohérence MCD / MCT / MOT | ✔ |

Lettres utilisées : C, R, U, D.
