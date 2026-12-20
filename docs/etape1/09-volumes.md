# L9 — Récapitulatif des volumes

Le [détail des 26 tables](../generated/futur/volumes.md) figure en annexe. Les estimations reposent sur les volumes de L2 et les colonnes de L8.

## 9.1 Méthode

- **Occurrences** = stock initial + croissance annuelle × horizon de **3 ans**, à partir de la
  volumétrie du livrable L2 (200 jours ouvrés, 40 semaines d'activité, H18).
- **Taille d'une ligne** = somme des tailles logiques des colonnes : texte à sa longueur maximale,
  nombre en chiffres compactés (précision ÷ 2 + 2 octets), entier 4 octets, date 7 octets,
  booléen 1 octet, texte long 500 octets. C'est une **borne haute** : les textes ne sont pas tous
  remplis à leur longueur maximale.
- **Index et espace libre** : + 50 % du volume des données.

## 9.2 Résultat

| Table | Occurrences à 3 ans | Volume |
|---|---|---|
| RAPPORT_VISITE | 324 000 | 170,9 Mo |
| CLIENT_PROSPECT | 230 000 | 140,4 Mo |
| Autres tables (24) | 503 365 | 18,1 Mo |
| **Données** | **1 057 365** | **329,4 Mo** |
| Index et espace libre | — | 164,7 Mo |
| **Total à prévoir** | | **494,1 Mo** |

## 9.3 Conclusion sur le stockage

Prévoir **environ 500 Mo sur trois ans** à activité constante, hors sauvegardes et pièces jointes. Les rapports de visite et les fiches clients représentent ensemble 311,3 Mo, soit près de 95 % des données. Une hausse du nombre de visites aura donc un effet direct sur le stockage.
