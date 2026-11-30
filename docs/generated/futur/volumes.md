<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# Récapitulatif des volumes — MLD — solution future

Horizon : **3 ans** (stock initial + croissance annuelle × horizon). Taille de ligne : somme des tailles logiques des colonnes (texte : longueur maximale ; nombre : chiffres compactés ; date : 7 octets).

| Table | Ligne (o) | Occurrences | Volume | Base de l'estimation |
|-------------------|---------|-----------|--------|----------------------------------------|
| RAPPORT_VISITE | 553 | 324 000 | 170,9 Mo | 100 000 prospection + 8 000 après-vente (L2) |
| CLIENT_PROSPECT | 648 | 230 000 | 142,1 Mo | énoncé ; renouvellement estimé à 5 %/an |
| RENDEZ_VOUS | 124 | 60 000 | 7,1 Mo | ≈ 20 % des visites (sociétés, rappels) |
| PROGRAMMER | 19 | 300 000 | 5,4 Mo | une ligne par visite de prospection programmée |
| COMMANDE | 219 | 12 000 | 2,5 Mo | énoncé |
| LIGNE_FRAIS | 37 | 60 000 | 2,1 Mo | ≈ 10 dépenses par note |
| COMPORTER | 25 | 36 000 | 878,9 Ko | ≈ 3 options par commande |
| FACTURE | 43 | 12 000 | 503,9 Ko | une par commande livrée |
| CONFIRMATION | 30 | 13 200 | 386,7 Ko | une par commande + 10 % de renvois |
| NOTE_FRAIS | 36 | 6 000 | 210,9 Ko | 50 vendeurs × 40 semaines |
| BULLETIN_PAIE | 57 | 1 800 | 100,2 Ko | 50 vendeurs × 12 mois |
| VENDEUR | 448 | 80 | 35,0 Ko | énoncé ; rotation estimée à 20 %/an |
| OPTION | 101 | 350 | 34,5 Ko | ≈ 10 par modèle |
| RELEVE_COMMANDES | 21 | 1 200 | 24,6 Ko | 2 par semaine × 5 constructeurs × 40 semaines |
| PROPOSER_COULEUR | 20 | 280 | 5,5 Ko | ≈ 8 couleurs par modèle |
| COULEUR | 60 | 55 | 3,2 Ko | estimation |
| MODELE | 88 | 35 | 3,0 Ko | énoncé ; renouvellement de gamme |
| AFFECTATION | 32 | 95 | 3,0 Ko | une par vendeur + mutations et arrivées |
| CONSTRUCTEUR | 430 | 5 | 2,1 Ko | H22 |
| TERRITOIRE | 84 | 20 | 1,6 Ko | énoncé |
| VENDEUR_SALARIE | 31 | 45 | 1,4 Ko | répartition estimée 60 / 40 |
| SEMAINE | 7 | 156 | 1,1 Ko | une par semaine |
| CHEF_TERRITOIRE | 244 | 4 | 976 o | 20 ÷ 5 |
| VENDEUR_INDEPENDANT | 26 | 35 | 910 o | répartition estimée 60 / 40 |
| REGION | 70 | 1 | 70 o | Casablanca-Settat |
| SMIG | 14 | 4 | 56 o | une revalorisation par an au plus |

| Synthèse | Valeur |
|---|---|
| Occurrences totales | 1 057 365 |
| Volume des données | 332,3 Mo |
| Index et espace libre (+50 %) | 166,2 Mo |
| **Volume total à prévoir** | **498,5 Mo** |
