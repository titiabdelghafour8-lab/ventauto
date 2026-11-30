<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# Diagramme des flux — situation actuelle

Flux d'information échangés aujourd'hui entre les acteurs. CLIENT et CONSTRUCTEUR sont externes au domaine étudié (consigne de l'énoncé). Les demandes d'essai et de documentation, hors périmètre (RG15), n'apparaissent pas. Les flux physiques (véhicules) sont mentionnés lorsqu'ils déclenchent un flux d'information. Les encaissements (acompte, solde) relèvent de la trésorerie, hors du domaine (L1).

## Acteurs

| Acteur | Nature | Rôle |
|--------------------------------------|-------|----------------------------------------|
| Client-prospect | externe | Particulier ou société prospecté, acheteur, puis suivi en après-vente. |
| Constructeur | externe | Reçoit les relevés de commandes et expédie les véhicules. |
| Vendeur | interne | Prospecte, visite, prend les commandes, rédige rapports et notes de frais. |
| Chef de territoire (service marketing) | interne | Prépare la prospection, traite rapports, commandes et notes de frais, tient le fichier clients. |
| Service vente | interne | Tient l'échéancier, adresse les relevés aux constructeurs, livre et facture. |
| Comptabilité | interne | Calcule et verse salaires, commissions et remboursements de frais. |
| Direction | interne | Destinataire des états de suivi commercial et après-vente. |

## Flux

| N° | Émetteur | Récepteur | Flux | Support | Fréquence |
|---|--------------------------------------|--------------------------------------|----------------------------------------|-------|-------------------------------|
| 1 | Chef de territoire (service marketing) | Vendeur | Liste des clients à prospecter | doc. 1 | hebdomadaire |
| 2 | Vendeur | Client-prospect | Prise de rendez-vous ou visite |  | ≈ 10 par jour et par vendeur |
| 3 | Client-prospect | Vendeur | Réponse à la visite (commande, essai, rendez-vous, documentation, refus) |  | à chaque visite |
| 4 | Vendeur | Client-prospect | Bon de commande signé (exemplaire 1) | doc. 6 | à chaque commande |
| 5 | Vendeur | Chef de territoire (service marketing) | Rapport de visite (exemplaire 2) | doc. 5 | quotidien |
| 6 | Vendeur | Chef de territoire (service marketing) | Bon de commande (exemplaire 3) | doc. 6 | à chaque commande |
| 7 | Chef de territoire (service marketing) | Service vente | Commandes vérifiées | doc. 6 | quotidien |
| 8 | Service vente | Constructeur | Relevé de commandes |  | 2 fois par semaine |
| 9 | Constructeur | Service vente | Avis d'expédition des véhicules |  | à chaque envoi |
| 10 | Service vente | Client-prospect | Avis de livraison et facture |  | à chaque livraison |
| 11 | Vendeur | Chef de territoire (service marketing) | Notes de frais accompagnées des rapports de visite | doc. 5 | hebdomadaire |
| 12 | Chef de territoire (service marketing) | Comptabilité | Notes de frais vérifiées et bons de commande |  | hebdomadaire |
| 13 | Comptabilité | Vendeur | Bulletin de paie, commissions et remboursement des frais |  | mensuel |
| 14 | Chef de territoire (service marketing) | Vendeur | Liste des clients d'après-vente à visiter | doc. 2 | mensuel |
| 15 | Vendeur | Client-prospect | Visite après-vente |  | 3 mois et 3 ans après livraison |
| 16 | Vendeur | Chef de territoire (service marketing) | Rapport de visite après-vente | doc. 5 | à chaque visite |
| 17 | Chef de territoire (service marketing) | Direction | État mensuel de suivi après-vente |  | mensuel |
| 18 | Service vente | Direction | État des commandes par période | doc. 3 | périodique |
