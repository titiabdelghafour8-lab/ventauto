<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# Diagramme des flux — solution future

Flux d'information après mise en place du système (choix d'orientation L6). Les acteurs sont les mêmes que dans la situation actuelle : l'organisation est conservée. Les flux papier en plusieurs exemplaires disparaissent au profit de la saisie unique ; deux flux apparaissent (retour pour correction, confirmation au client) et la paie devient un flux mensuel unique vers la comptabilité.

## Acteurs

| Acteur | Nature | Rôle |
|--------------------------------------|-------|----------------------------------------|
| Client-prospect | externe | Prospecté, acheteur, suivi en après-vente. |
| Constructeur | externe | Reçoit les relevés, expédie les véhicules. |
| Vendeur | interne | Saisit visites, frais et commandes à la source. |
| Chef de territoire (service marketing) | interne | Présélectionne, valide, clôture la paie. |
| Service vente | interne | Relevés, livraisons, factures, confirmations. |
| Comptabilité | interne | Verse la paie à partir de l'export mensuel. |
| Direction | interne | Consulte les tableaux de bord. |

## Flux

| N° | Émetteur | Récepteur | Flux | Support | Fréquence |
|---|--------------------------------------|--------------------------------------|----------------------------------------|-------|-------------------------------|
| 1 | Chef de territoire (service marketing) | Vendeur | Liste hebdomadaire des clients à prospecter (présélection assistée) | doc. 1 | hebdomadaire |
| 2 | Vendeur | Client-prospect | Prise de rendez-vous ou visite |  | ≈ 10 par jour et par vendeur |
| 3 | Client-prospect | Vendeur | Réponse à la visite |  | à chaque visite |
| 4 | Vendeur | Client-prospect | Récapitulatif de commande signé | doc. 6 | à chaque commande |
| 5 | Vendeur | Chef de territoire (service marketing) | Rapport de visite et frais saisis (à valider) | doc. 5 | quotidien |
| 6 | Vendeur | Chef de territoire (service marketing) | Commande saisie (à valider) | doc. 6 | temps réel |
| 7 | Chef de territoire (service marketing) | Vendeur | Rapport ou commande à corriger |  | si anomalie |
| 8 | Chef de territoire (service marketing) | Service vente | Commande validée |  | temps réel |
| 9 | Service vente | Client-prospect | Confirmation de commande (courriel ou SMS) |  | à chaque validation |
| 10 | Service vente | Constructeur | Relevé de commandes |  | lundi et jeudi |
| 11 | Constructeur | Service vente | Avis d'expédition des véhicules |  | à chaque envoi |
| 12 | Service vente | Client-prospect | Avis de livraison et facture |  | à chaque livraison |
| 13 | Chef de territoire (service marketing) | Comptabilité | Clôture mensuelle de la paie (bulletins et export) |  | mensuel |
| 14 | Comptabilité | Vendeur | Bulletin de paie et versement |  | mensuel |
| 15 | Chef de territoire (service marketing) | Vendeur | Liste des visites après-vente (échéances et retards) | doc. 2 | mensuel |
| 16 | Vendeur | Client-prospect | Visite après-vente |  | 3 mois et 3 ans après livraison |
| 17 | Vendeur | Chef de territoire (service marketing) | Rapport de visite après-vente saisi | doc. 5 | à chaque visite |
| 18 | Chef de territoire (service marketing) | Direction | Suivi mensuel après-vente |  | mensuel |
| 19 | Service vente | Direction | Statistiques des commandes (tableaux de bord) | doc. 3 | hebdomadaire et mensuel |
