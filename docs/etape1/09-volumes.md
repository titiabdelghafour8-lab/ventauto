# L9 — Récapitulatif des volumes

Le volume est calculé par l'outil du projet à partir du MLD (L8) et des occurrences déclarées dans
[`model/futur/volumes.yaml`](../../model/futur/volumes.yaml) ; la cohérence est contrôlée : chaque
table du MLD a une estimation et toute estimation correspond à une table. Le détail par table est
dans le [récapitulatif généré](../generated/futur/volumes.md).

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
| RAPPORT_VISITE | 324 000 | ≈ 171 Mo |
| CLIENT_PROSPECT | 230 000 | ≈ 142 Mo |
| Autres tables (24) | ≈ 503 000 | ≈ 19 Mo |
| **Données** | **≈ 1,06 million** | **≈ 332 Mo** |
| **Total avec index (+ 50 %)** | | **≈ 500 Mo** |

## 9.3 Conclusion sur le stockage

- Deux tables représentent **94 % du volume** : les rapports de visite (commentaire libre) et le
  fichier clients-prospects. Ce sont elles qu'il faudra indexer avec soin (recherche du fichier,
  historique des visites) et purger (anonymisation des prospects inactifs, RG38).
- Même en tenant compte de l'extension à trois régions (activité × 3) et d'une marge de sécurité ×2,
  le besoin reste de l'ordre de **3 Go**, très en deçà des 20 Go de la base Oracle Autonomous
  Database du niveau gratuit d'Oracle Cloud : **le stockage n'est pas une contrainte du projet**.
- La performance (recherche parmi 200 000 fiches en moins d'une seconde, ENF-09) dépendra des index,
  pas du volume ; elle sera mesurée en Étape 2 sur un jeu de données de ce volume.
