<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# MCT — solution future

## Événements et résultats

| Code | Événement / résultat | Nature |
|----|----------------------------------------|--------|
| E01 | Début de semaine | temporel |
| E02 | Demande ou proposition de rendez-vous | externe |
| E03 | Visite effectuée | externe |
| E04 | Fin de journée | temporel |
| E21 | Bon de commande signé par le client | externe |
| E22 | Lundi et jeudi | temporel |
| E23 | Véhicule livré au client | externe |
| E31 | Début de mois | temporel |
| E41 | Fin de mois | temporel |
| E51 | Demande de statistiques ou de consultation | externe |
| E61 | Évolution de l'organisation ou du catalogue | externe |
| E62 | Échéance annuelle de conservation | temporel |
| I11 | Rapport et frais saisis | interne |
| I12 | Notes de frais validées | interne |
| I21 | Commande saisie | interne |
| I22 | Commande validée | interne |
| R11 | Listes hebdomadaires à prospecter (doc. 1) | resultat |
| R12 | Rendez-vous enregistré | resultat |
| R13 | Rapports validés et fichier client à jour | resultat |
| R14 | Rapport ou frais à corriger | resultat |
| R21 | Commande à corriger | resultat |
| R22 | Confirmation envoyée au client | resultat |
| R23 | Relevé de commandes envoyé au constructeur | resultat |
| R24 | Facture émise | resultat |
| R31 | Listes mensuelles de visites après-vente (doc. 2) | resultat |
| R32 | État mensuel de suivi après-vente | resultat |
| R41 | Bulletins de paie et export comptable | resultat |
| R51 | Statistiques ou fiche consultée | resultat |
| R61 | Référentiels à jour | resultat |
| R62 | Prospects inactifs anonymisés | resultat |

## P1 — Prospection et visites

| Opération | Synchronisation | Actions | Règles d'émission | Règles de gestion |
|----------------------------------------|---------------|----------------------------------------|----------------------------------------|----------------------------|
| **OP11** Préparer la prospection hebdomadaire | E01 | Calculer le score de priorité des prospects de chaque territoire ; Proposer au chef, par vendeur, les prospects classés ; Enregistrer la présélection du chef ; Éditer la liste de chaque vendeur | R11 | RG09, RG39 |
| **OP12** Enregistrer un rendez-vous | E02 | Vérifier le client et le vendeur ; Enregistrer date et heure | R12 | RG24, RG36 |
| **OP13** Enregistrer une visite et ses frais | E03 | Saisir le rapport (résultat, type de visite, rendez-vous honoré) ; Mettre à jour la fiche client (représentant, consentement) ; Saisir les dépenses dans la note de frais de la semaine ; Contrôler le plafond de frais de restaurant | I11 si frais dans le plafond ; R14 si plafond de restaurant dépassé | RG10, RG18, RG27, RG28, RG29 |
| **OP14** Valider les rapports et les frais | I11 ET E04 | Contrôler les rapports du jour ; Valider ou renvoyer ; Valider les notes de frais complètes | R13 si rapport conforme ; I12 si note de frais complète et conforme ; R14 si anomalie | RG08, RG14, RG27, RG29 |

## P2 — Vente

| Opération | Synchronisation | Actions | Règles d'émission | Règles de gestion |
|----------------------------------------|----------------------------------------|----------------------------------------|----------------------------------------|----------------------|
| **OP21** Enregistrer la commande | E21 | Choisir le modèle, les couleurs et les options proposés pour ce modèle ; Figer les prix du véhicule et des options ; Saisir remise, reprise, acompte, mode de paiement, livraison prévue ; Calculer total, total à payer et solde | I21 | RG12, RG13, RG23, RG25 |
| **OP22** Valider la commande | I21 | Contrôler le bon et sa cohérence avec le rapport ; Valider ou renvoyer au vendeur | I22 si commande conforme ; R21 si commande non conforme | RG16, RG30 |
| **OP23** Confirmer la commande au client | I22 | Produire le récapitulatif PDF ; Envoyer par courriel ou SMS ; Tracer l'envoi | R22 | RG35 |
| **OP24** Établir les relevés de commandes | I22 ET E22 (au moins une commande validée non transmise) | Regrouper par constructeur les commandes validées ; Produire et envoyer un relevé par constructeur ; Passer les commandes à l'état transmise | R23 | RG17, RG30 |
| **OP25** Enregistrer la livraison et facturer | E23 | Enregistrer la date de livraison effective ; Émettre la facture (numéro séquentiel, HT, TVA, TTC) ; Calculer les échéances après-vente | R24 | RG17, RG34, RG30, RG40 |

## P3 — Après-vente

| Opération | Synchronisation | Actions | Règles d'émission | Règles de gestion |
|----------------------------------------|---------------|----------------------------------------|-----------------|-----------------|
| **OP31** Planifier les visites après-vente | E31 | Sélectionner les échéances du mois et les visites en retard ; Éditer la liste de chaque vendeur | R31 | RG20, RG21, RG40 |
| **OP32** Éditer le suivi après-vente | E31 | Comparer visites prévues et réalisées du mois écoulé ; Éditer l'état de suivi | R32 | RG22 |

## P4 — Paie des vendeurs

| Opération | Synchronisation | Actions | Règles d'émission | Règles de gestion |
|-----------------------------------|----------------------------------------|----------------------------------------|-----------------|----------------------------|
| **OP41** Clôturer la paie mensuelle | E41 ET I12 (toutes les notes de frais du mois validées) | Calculer le chiffre d'affaires et la commission de chaque vendeur ; Appliquer le SMIG en vigueur aux salariés ; Rembourser les notes de frais validées ; Établir les bulletins et l'export comptable | R41 | RG06, RG07, RG19, RG32, RG33 |

## P5 — Pilotage et consultation

| Opération | Synchronisation | Actions | Règles d'émission | Règles de gestion |
|----------------------------------------|---------------|----------------------------------------|-----------------|-----------------|
| **OP51** Produire statistiques et consultations | E51 | Classer les commandes par territoire, vendeur et modèle (semaine, mois) ; Rechercher et afficher une fiche client limitée aux territoires du demandeur | R51 |  |

## P6 — Référentiels et conformité

| Opération | Synchronisation | Actions | Règles d'émission | Règles de gestion |
|----------------------------------------|---------------|----------------------------------------|-----------------|----------------------------|
| **OP61** Mettre à jour les référentiels | E61 | Créer ou modifier régions, territoires, chefs, vendeurs et affectations ; Mettre à jour constructeurs, modèles, options, couleurs et SMIG ; Importer de nouveaux prospects | R61 | RG01, RG02, RG31, RG32, RG37 |
| **OP62** Anonymiser les prospects inactifs | E62 | Repérer les prospects sans contact depuis la durée de conservation ; Anonymiser leurs données | R62 | RG38 |
