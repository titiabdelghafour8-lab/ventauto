# L2 — Activité et structure du domaine étudié

## 2.1 Unités d'organisation

```mermaid
flowchart TD
    DIR[Direction<br/>siège Casablanca]
    DIR --> MKT[Service marketing<br/>4 chefs de territoire]
    DIR --> VTE[Service vente]
    DIR --> CPT[Comptabilité]
    MKT --> T1[Territoires 1 à 5<br/>équipes de vendeurs]
    MKT --> T2[Territoires 6 à 10]
    MKT --> T3[Territoires 11 à 15]
    MKT --> T4[Territoires 16 à 20]
```

| Unité | Effectif | Rôle dans le domaine |
|---|---|---|
| Direction | — | Fixe la politique commerciale ; destinataire des états de commandes et de suivi après-vente. |
| Service marketing | 4 chefs de territoire (20 territoires ÷ 5) | Prépare la prospection, contrôle rapports, commandes et notes de frais, tient le fichier clients-prospects. |
| Équipes de territoire | ≈ 50 vendeurs (≈ 2,5 par territoire, ≈ 12,5 par chef) | Prospectent, visitent, prennent les commandes, assurent le suivi après-vente. |
| Service vente | — | Tient l'échéancier, adresse les relevés aux constructeurs, livre et facture. |
| Comptabilité | — | Paie (fixe, commissions), remboursement des frais. Interface du domaine. |

## 2.2 Acteurs

| Acteur | Nature | Description |
|---|---|---|
| Client-prospect | Externe | Particulier ou société du fichier général (≈ 200 000 références). |
| Constructeur | Externe | Constructeur étranger (≈ 5, hypothèse H22) qui reçoit les relevés et expédie les véhicules. |
| Vendeur | Interne | Salarié (fixe SMIG + commission) ou indépendant multicarte (commission seule). |
| Chef de territoire | Interne | Responsable de 5 territoires ; membre du service marketing. |
| Service vente | Interne | Gestion des commandes après vérification, relevés, livraisons, factures. |
| Comptabilité | Interne (interface) | Paie et remboursements mensuels. |
| Direction | Interne | Pilotage. |

## 2.3 Volumétrie

Les chiffres clés de l'énoncé ne sont cohérents entre eux qu'avec **≈ 200 jours ouvrés de
prospection par an** (hypothèse H18) :

> 50 vendeurs × 10 visites/jour × 200 jours = **100 000 visites** ; à 1 vente pour 25 visites
> → **4 000 ventes/an** (chiffre de l'énoncé). 4 000 × 150 000 DH = **600 MDH** (CA de l'énoncé).
> Avec 250 jours, on obtiendrait 5 000 ventes, incompatible avec l'énoncé.

Légende : **É** donnée de l'énoncé · **C** calculée · **H** issue d'une hypothèse documentée.

### Référentiels

| Objet | Volume | Origine |
|---|---|---|
| Territoires | 20 | É |
| Chefs de territoire | 4 | C : 20 ÷ 5 |
| Vendeurs | ≈ 50 | É |
| Constructeurs | ≈ 5 | H22 |
| Modèles | ≈ 20 | É |
| Options | ≈ 200 | C : 20 modèles × 10 |
| Clients-prospects | ≈ 200 000 | É |

### Activité

| Objet | Par jour ouvré | Par semaine | Par mois | Par an | Calcul |
|---|---|---|---|---|---|
| Visites de prospection | 500 | 2 500 | ≈ 8 300 | **100 000** | 50 × 10 × 200 j |
| Lignes des listes à prospecter | — | 2 500 | — | 100 000 | une ligne par visite programmée |
| Listes hebdomadaires à prospecter | — | 50 | — | ≈ 2 000 | une par vendeur et par semaine de prospection (40) |
| Commandes (bons de commande) | 20 | 100 | ≈ 333 | **4 000** | 100 000 ÷ 25 |
| Options commandées | — | — | ≈ 1 000 | ≈ 12 000 | H : ≈ 3 options par commande (estimation) |
| Visites après-vente (régime établi) | 40 | — | ≈ 667 | **8 000** | 2 visites × 4 000 ventes |
| Rapports de visite (total) | 540 | — | ≈ 9 000 | **108 000** | 100 000 + 8 000 |
| Relevés de commandes | — | 10 | ≈ 43 | 520 | 2 par semaine × 5 constructeurs × 52 |
| Commandes par relevé | — | — | — | ≈ 7,7 | 4 000 ÷ 520 |
| Factures | 20 | — | ≈ 333 | 4 000 | une par commande livrée (H15) |
| Notes de frais | — | 50 | ≈ 217 | 2 600 | 50 vendeurs × 52 semaines |
| Bulletins de paie vendeurs | — | — | 50 | 600 | 50 × 12 |

### Charge par poste (ce que les chiffres révèlent)

| Indicateur | Valeur | Commentaire |
|---|---|---|
| Rapports à traiter par chef de territoire | **≈ 135 par jour** | 108 000 ÷ 200 j ÷ 4 chefs : charge manuelle très élevée (mise à jour et reclassement de fiches). |
| Commandes par vendeur | ≈ 80 / an, 1,6 / semaine | CA moyen ≈ 12 MDH par vendeur. |
| Visites après-vente par vendeur | ≈ 13 / mois | Planification mensuelle indispensable. |
| Rotation du fichier | ≈ 2 ans | 100 000 visites/an pour 200 000 fiches : chaque prospect vu en moyenne tous les deux ans. |
| Documents papier produits | ≈ 228 000 feuillets / an | Rapports en 2 exemplaires (216 000) + bons en 3 exemplaires (12 000). |

Le volume de stockage de la future base sera établi au livrable L9 à partir du MLD.

## 2.4 Documents en circulation

| Doc. | Document | Émetteur → destinataire | Fréquence |
|---|---|---|---|
| 1 | Liste des clients à prospecter | Chef → vendeur | Hebdomadaire |
| 2 | Liste des clients d'après-vente à visiter | Chef → vendeur | Mensuelle |
| 3 | État des commandes par période | Service vente → direction | Périodique |
| 4 | Fiche client-prospect | Tenue par le chef | Mise à jour quotidienne |
| 5 | Rapport de visite (avec note de frais) | Vendeur → chef | À chaque visite |
| 6 | Bon de commande (3 exemplaires) | Vendeur → client, vendeur, marketing | À chaque commande |
