<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# MCT — solution future

## Événements et résultats

| Code | Événement / résultat | Nature |
|----|----------------------------------------|--------|
| E01 | Début de semaine | temporel |
| E02 | Demande ou proposition de rendez-vous | externe |
| E03 | Visite effectuée | externe |
| E04 | Clôture hebdomadaire | temporel |
| E21 | Bon signé | externe |
| E22 | Échéance du lot | temporel |
| E23 | Véhicule livré | externe |
| E31 | Début de mois | temporel |
| E41 | Fin de mois | temporel |
| E51 | Demande de consultation | externe |
| E52 | Fin de semaine ou de mois | temporel |
| E61 | Évolution de l'organisation ou du catalogue | externe |
| I12 | Frais contrôlés ou absence de frais | interne |
| I22 | Bon validé | interne |
| I23 | Bon transmis | interne |
| R11 | Listes hebdomadaires à prospecter (doc. 1) | resultat |
| R12 | Rendez-vous enregistré | resultat |
| R13 | Rapports validés et fichier client à jour | resultat |
| R14 | Rapport ou frais à corriger | resultat |
| R21 | Bon à corriger | resultat |
| R22 | Confirmation envoyée | resultat |
| R23 | Relevé envoyé | resultat |
| R24 | Facture émise | resultat |
| R31 | Listes mensuelles de visites après-vente (doc. 2) | resultat |
| R32 | État mensuel de suivi après-vente | resultat |
| R41 | Bulletins de paie et export comptable | resultat |
| R51 | Fiche consultée | resultat |
| R53 | Consultation refusée | resultat |
| R52 | État des commandes par période (doc. 3) | resultat |
| R61 | Référentiels à jour | resultat |

## P1 — Prospection et visites

| Opération | Synchronisation | Actions | Règles d'émission | Règles de gestion |
|----------------------------------------|---------------|----------------------------------------|----------------------------------------|----------------------------------------|
| **OP11** Préparer la prospection hebdomadaire | E01 | Sélectionner les fiches du territoire ; Présenter les dernières visites et les achats au chef de territoire ; Enregistrer la présélection du chef ; Éditer la liste de chaque vendeur | R11 | RG09, RG39 |
| **OP12** Enregistrer un rendez-vous | E02 | Vérifier le client et le vendeur ; Enregistrer date et heure | R12 | RG24, RG36 |
| **OP13** Traiter les visites et les frais | E03 ET E04 | Rapprocher les visites de la semaine et les éventuels rendez-vous ; Compléter les rapports de vente déjà ouverts ou créer les autres rapports ; Actualiser la fiche client et contrôler les dépenses de la semaine ; Valider les rapports et les notes conformes | R13 si rapport conforme ; I12 si note validée ou aucun frais ; R14 si anomalie ou dépassement | RG08, RG10, RG14, RG18, RG27, RG28, RG29 |

## P2 — Vente

| Opération | Synchronisation | Actions | Règles d'émission | Règles de gestion |
|----------------------------------------|----------------------------|----------------------------------------|----------------------------------------|----------------------------------------|
| **OP21** Traiter la commande ferme | E21 | Identifier le client et la visite de résultat C ; Contrôler le modèle, les deux teintes, les options et les conditions signées ; Figer les prix, calculer le solde et vérifier la cohérence du bon ; Si conforme, actualiser le carnet et confirmer la prise de commande | R21 si non conforme ; I22 si conforme ; R22 si conforme et envoi réussi | RG12, RG13, RG16, RG23, RG25, RG30, RG35 |
| **OP24** Établir les relevés de commandes | I22 ET E22 (bons en attente) | Regrouper par constructeur les commandes validées ; Produire et envoyer un relevé par constructeur ; Préparer les éléments de facturation aux prix convenus ; Passer les commandes à l'état transmise | R23 ; I23 | RG17, RG30 |
| **OP25** Enregistrer la livraison et facturer | I23 ET E23 (même commande) | Enregistrer la date de livraison effective ; Émettre la facture (numéro séquentiel, HT, TVA, TTC) ; Calculer les échéances après-vente | R24 | RG17, RG34, RG30, RG40 |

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
|---------------------------------|---------------|----------------------------------------|----------------------------------------|-----------------|
| **OP51** Consulter une fiche | E51 | Vérifier le périmètre du chef ; Restituer la fiche et son historique si autorisé | R51 si accès autorisé ; R53 si hors périmètre |  |
| **OP52** Établir les statistiques | E52 | Ventiler les commandes fermes par territoire à la vente, vendeur et modèle ; Totaliser les nombres et valeurs par modèle puis pour la période | R52 |  |

## P6 — Gestion des référentiels

| Opération | Synchronisation | Actions | Règles d'émission | Règles de gestion |
|---------------------------------------|---------------|----------------------------------------|-----------------|----------------------------|
| **OP61** Mettre à jour les référentiels | E61 | Créer ou modifier régions, territoires, chefs, vendeurs et affectations ; Mettre à jour constructeurs, modèles, options, couleurs et SMIG ; Importer de nouveaux prospects | R61 | RG01, RG02, RG31, RG32, RG37 |
