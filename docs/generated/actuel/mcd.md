<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# Dictionnaire des données — MCD — situation actuelle

Modèle conceptuel des données de la gestion commerciale de Ventauto tel qu'elle fonctionne aujourd'hui (fichiers et documents papier). Il sert de base à l'étude critique (bilan) et sera actualisé en phase 2 pour la solution informatisée.

## Entités (15)

| Entité | Libellé | Identifiant | Description | Règles / hypothèses |
|---------------------|------------------------------|-------------------|----------------------------------------|----------------------------------------|
| `CHEF_TERRITOIRE` | Chef de territoire | num_chef | Membre du service marketing responsable de 5 territoires. | RG02 |
| `TERRITOIRE` | Territoire de vente | code_territoire | Subdivision géographique de la région (arrondissement, préfecture ou province). | RG01 |
| `VENDEUR` | Vendeur (représentant) | num_vendeur | Membre d'une équipe de territoire ; salarié ou indépendant multicarte. | RG04, RG05, H10 |
| `VENDEUR_SALARIE` | Vendeur salarié | hérité de `VENDEUR` | Perçoit un fixe égal au SMIG et une commission. | RG06 |
| `VENDEUR_INDEPENDANT` | Vendeur indépendant multicarte | hérité de `VENDEUR` | Rémunéré uniquement à la commission ; travaille aussi pour d'autres sociétés. | RG07 |
| `CLIENT_PROSPECT` | Client-prospect | num_client | Fiche du fichier général (doc. 4) ; ≈ 200 000 références. | H02, H04, H05 |
| `SEMAINE` | Semaine de prospection | date_lundi | Période hebdomadaire de la liste à prospecter (doc. 1). | H20 |
| `RAPPORT_VISITE` | Rapport de visite | num_rapport | Compte rendu d'une visite de prospection ou d'après-vente (doc. 5), portant la note de frais. | RG10, H11, H12, H23 |
| `CONSTRUCTEUR` | Constructeur | code_constructeur | Constructeur étranger dont Ventauto distribue les véhicules. | RG26, H22 |
| `MODELE` | Modèle (type de véhicule) | code_modele | Une vingtaine de modèles au catalogue. |  |
| `OPTION` | Option | num_option | Équipement optionnel propre à un modèle (≈ 10 par modèle) ; identifié relativement au modèle. | RG13 |
| `COULEUR` | Couleur | code_couleur | Teinte extérieure ou garnissage intérieur codifié. | H09 |
| `COMMANDE` | Commande (bon de commande) | num_commande | Bon de commande signé par le client (doc. 6) ; porte sur un seul véhicule. | RG12, RG16, RG23, RG25, H06, H07, H08, H19 |
| `RELEVE_COMMANDES` | Relevé de commandes | num_releve | Relevé adressé deux fois par semaine à un constructeur pour l'envoi des véhicules. | RG17, H14 |
| `FACTURE` | Facture | num_facture | Facture adressée au client pour une commande livrée. | RG17, H15 |

## Associations (19)

| Association | Libellé | Rôles (cardinalités) | Propriétés | Règles / hypothèses |
|-------------------|------------------------------|----------------------------------------|--------------------|-------------------|
| `RESPONSABLE` | est responsable de | CHEF_TERRITOIRE (1,n) ; TERRITOIRE (1,1) |  | RG02 |
| `AFFECTER` | est affecté à | VENDEUR (1,1) ; TERRITOIRE (1,n) |  | RG04, H01 |
| `RATTACHER` | est rattaché à | CLIENT_PROSPECT (1,1) ; TERRITOIRE (0,n) |  | H02 |
| `SUIVRE` | est suivi par | CLIENT_PROSPECT (0,1) ; VENDEUR (0,n) |  | H03 |
| `PROGRAMMER` | est programmé pour visite | VENDEUR (0,n) ; CLIENT_PROSPECT (0,n) ; SEMAINE (1,n) |  | RG09 |
| `ETABLIR` | établit | VENDEUR (0,n) ; RAPPORT_VISITE (1,1) |  | H11 |
| `CONCERNER` | concerne | RAPPORT_VISITE (1,1) ; CLIENT_PROSPECT (0,n) |  | H11 |
| `FABRIQUER` | est fabriqué par | MODELE (1,1) ; CONSTRUCTEUR (1,n) |  | RG26, H16 |
| `PROPOSER_OPTION` | propose | MODELE (0,n) ; OPTION (1,1 R) |  | RG13 |
| `PROPOSER_COULEUR` | est disponible en | MODELE (1,n) ; COULEUR (1,n) |  | H09 |
| `CONCLURE` | conclut | RAPPORT_VISITE (0,1) ; COMMANDE (1,1) |  | RG12, H06 |
| `PORTER_SUR` | porte sur | COMMANDE (1,1) ; MODELE (0,n) |  | RG25 |
| `TEINTE_EXTERIEURE` | a pour couleur extérieure | COMMANDE (1,1) ; COULEUR (0,n) |  | RG25 |
| `TEINTE_INTERIEURE` | a pour couleur intérieure | COMMANDE (1,1) ; COULEUR (0,n) |  | RG25 |
| `COMPORTER` | comporte | COMMANDE (0,n) ; OPTION (0,n) | prix_option_applique | RG12, RG23, H08 |
| `FIGURER` | figure sur | COMMANDE (0,1) ; RELEVE_COMMANDES (1,n) |  | RG17, H14 |
| `ADRESSER` | est adressé à | RELEVE_COMMANDES (1,1) ; CONSTRUCTEUR (0,n) |  | RG17, H14 |
| `FACTURER` | facture | FACTURE (1,1) ; COMMANDE (0,1) |  | RG17, H15 |
| `SUIVI_APRES_VENTE` | assure le suivi après-vente de | RAPPORT_VISITE (0,1) ; COMMANDE (0,n) |  | RG20, H13 |

## Spécialisations

| Sur-type | Sous-types | Contrainte | Règles |
|--------|------------------------------------|----------|------|
| VENDEUR | VENDEUR_SALARIE, VENDEUR_INDEPENDANT | XT | RG05 |

## Propriétés (61)

| Code | Libellé | Type | Porteur | Id. | Oblig. | Remarque |
|--------------------------|----------------------------------------|----------------------------------|-------------------|---|------|----------------------------------------|
| `num_chef` | Numéro du chef de territoire | Entier | CHEF_TERRITOIRE | ✔ | ✔ |  |
| `nom_chef` | Nom | Texte(60) | CHEF_TERRITOIRE |  | ✔ |  |
| `prenom_chef` | Prénom | Texte(60) | CHEF_TERRITOIRE |  | ✔ |  |
| `tel_chef` | Téléphone | Texte(20) | CHEF_TERRITOIRE |  | ✔ | Figure sur la liste à prospecter (doc. 1). |
| `code_territoire` | Code territoire | Texte(10) | TERRITOIRE | ✔ | ✔ |  |
| `nom_territoire` | Nom du territoire | Texte(60) | TERRITOIRE |  | ✔ |  |
| `num_vendeur` | Numéro du représentant | Entier | VENDEUR | ✔ | ✔ |  |
| `nom_vendeur` | Nom | Texte(60) | VENDEUR |  | ✔ |  |
| `prenom_vendeur` | Prénom | Texte(60) | VENDEUR |  | ✔ |  |
| `adresse_vendeur` | Adresse | Texte(200) | VENDEUR |  | ✔ |  |
| `tel_vendeur` | Téléphone | Texte(20) | VENDEUR |  | ✔ |  |
| `taux_commission` | Taux de commission | Décimal(5,2) | VENDEUR |  | ✔ | En % du CA réalisé (H10). |
| `num_cnss` | Numéro d'immatriculation CNSS | Texte(20) | VENDEUR_SALARIE |  | ✔ |  |
| `date_embauche` | Date d'embauche | Date | VENDEUR_SALARIE |  | ✔ |  |
| `ice_independant` | Identifiant commun de l'entreprise (ICE) | Texte(15) | VENDEUR_INDEPENDANT |  | ✔ |  |
| `date_debut_contrat` | Date de début du contrat d'agent | Date | VENDEUR_INDEPENDANT |  | ✔ |  |
| `num_client` | Numéro client | Entier | CLIENT_PROSPECT | ✔ | ✔ |  |
| `civilite` | Civilité | Énuméré{M, MME, MLLE} | CLIENT_PROSPECT |  |  | Sans objet pour une société. |
| `nom_client` | Nom ou raison sociale | Texte(100) | CLIENT_PROSPECT |  | ✔ |  |
| `prenom_client` | Prénom | Texte(60) | CLIENT_PROSPECT |  |  |  |
| `type_client` | Type de client | Énuméré{PARTICULIER, SOCIETE} | CLIENT_PROSPECT |  | ✔ | Les sociétés font l'objet d'un rendez-vous préalable (RG24). |
| `profession` | Profession | Texte(60) | CLIENT_PROSPECT |  |  |  |
| `adresse_client` | Adresse | Texte(200) | CLIENT_PROSPECT |  | ✔ |  |
| `ville_client` | Ville | Texte(60) | CLIENT_PROSPECT |  | ✔ |  |
| `tel_client` | Téléphone | Texte(20) | CLIENT_PROSPECT |  |  |  |
| `date_lundi` | Date du lundi de la semaine | Date | SEMAINE | ✔ | ✔ |  |
| `num_rapport` | Numéro du rapport | Entier | RAPPORT_VISITE | ✔ | ✔ |  |
| `date_visite` | Date de la visite | Date | RAPPORT_VISITE |  | ✔ |  |
| `type_visite` | Type de visite | Énuméré{PROSPECTION, APRES_VENTE} | RAPPORT_VISITE |  | ✔ |  |
| `resultat_visite` | Résultat de la visite | Énuméré{C, E, R, N, D} | RAPPORT_VISITE |  | ✔ | Résultat commercial, pour tout type de visite (H23) : C commande, E essai, R rendez-vous, N refus, D documentation. |
| `montant_frais` | Montant de la note de frais (DH) | Décimal(8,2) | RAPPORT_VISITE |  |  |  |
| `justificatif_frais` | Justificatif fourni | Booléen | RAPPORT_VISITE |  | ✔ | O / N sur le doc. 5. |
| `code_constructeur` | Code constructeur | Texte(10) | CONSTRUCTEUR | ✔ | ✔ |  |
| `nom_constructeur` | Nom | Texte(60) | CONSTRUCTEUR |  | ✔ |  |
| `pays_constructeur` | Pays | Texte(60) | CONSTRUCTEUR |  | ✔ |  |
| `adresse_constructeur` | Adresse d'envoi des relevés | Texte(200) | CONSTRUCTEUR |  | ✔ |  |
| `code_modele` | Code modèle | Texte(10) | MODELE | ✔ | ✔ |  |
| `lib_modele` | Désignation du modèle | Texte(60) | MODELE |  | ✔ |  |
| `prix_catalogue_ttc` | Prix catalogue TTC (DH) | Décimal(12,2) | MODELE |  | ✔ |  |
| `num_option` | Numéro d'option dans le modèle | Entier | OPTION | ✔ | ✔ |  |
| `lib_option` | Désignation de l'option | Texte(80) | OPTION |  | ✔ |  |
| `prix_option_ttc` | Prix catalogue TTC (DH) | Décimal(10,2) | OPTION |  | ✔ |  |
| `code_couleur` | Code couleur | Texte(10) | COULEUR | ✔ | ✔ |  |
| `lib_couleur` | Libellé | Texte(40) | COULEUR |  | ✔ |  |
| `type_couleur` | Type | Énuméré{EXTERIEURE, INTERIEURE} | COULEUR |  | ✔ |  |
| `num_commande` | Numéro du bon de commande | Entier | COMMANDE | ✔ | ✔ |  |
| `date_commande` | Date de la commande | Date | COMMANDE |  | ✔ |  |
| `annee_vehicule` | Année (millésime) du véhicule | Entier | COMMANDE |  | ✔ |  |
| `prix_vehicule_ttc` | Prix du véhicule TTC appliqué (DH) | Décimal(12,2) | COMMANDE |  | ✔ | Figé à la signature (H08). |
| `taux_remise` | Taux de remise (%) | Décimal(5,2) | COMMANDE |  |  |  |
| `lib_reprise` | Véhicule repris | Texte(100) | COMMANDE |  |  |  |
| `montant_reprise` | Montant de la reprise (DH) | Décimal(12,2) | COMMANDE |  |  |  |
| `montant_acompte` | Acompte versé (DH) | Décimal(12,2) | COMMANDE |  |  |  |
| `mode_paiement` | Mode de paiement | Énuméré{COMPTANT, CREDIT, LEASING} | COMMANDE |  | ✔ |  |
| `date_livraison_prevue` | Date de livraison prévue | Date | COMMANDE |  | ✔ | Alimente l'échéancier (RG16). |
| `date_livraison_effective` | Date de livraison effective | Date | COMMANDE |  |  |  |
| `num_releve` | Numéro du relevé | Entier | RELEVE_COMMANDES | ✔ | ✔ |  |
| `date_releve` | Date d'émission | Date | RELEVE_COMMANDES |  | ✔ |  |
| `num_facture` | Numéro de facture | Entier | FACTURE | ✔ | ✔ |  |
| `date_facture` | Date de facture | Date | FACTURE |  | ✔ |  |
| `prix_option_applique` | Prix de l'option appliqué (DH) | Décimal(10,2) | COMPORTER |  | ✔ |  |

## Contraintes d'intégrité

| Code | Type | Description | Objets | Règles |
|----|----|----------------------------------------|----------------------------------------|----------|
| CI01 | I | Les options d'une commande appartiennent au modèle commandé : pour tout couple (commande, option) de COMPORTER, le modèle de l'option (PROPOSER_OPTION) est celui de la commande (PORTER_SUR). | COMPORTER, PROPOSER_OPTION, PORTER_SUR | RG13 |
| CI02 | I | Les couleurs d'une commande sont proposées pour le modèle commandé (PROPOSER_COULEUR) ; la couleur extérieure est de type EXTERIEURE et la couleur intérieure de type INTERIEURE. | TEINTE_EXTERIEURE, TEINTE_INTERIEURE, PROPOSER_COULEUR, PORTER_SUR | RG25 |
| CI03 | I | Un relevé ne contient que des commandes de modèles fabriqués par le constructeur destinataire. | FIGURER, ADRESSER, PORTER_SUR, FABRIQUER | RG17 |
| CI04 | CIF | Contrainte d'intégrité fonctionnelle sur la ternaire PROGRAMMER : (CLIENT_PROSPECT, SEMAINE) → VENDEUR. Une semaine donnée, un client figure sur la liste d'un seul vendeur. | PROGRAMMER | RG09 |
| CI05 | V | Un rapport qui conclut une commande a pour résultat C ; un rapport de suivi après-vente est de type APRES_VENTE et un rapport de type APRES_VENTE assure le suivi d'une commande. Un même rapport après-vente peut conclure une nouvelle commande (réachat, H23). | CONCLURE, SUIVI_APRES_VENTE, RAPPORT_VISITE | RG10, RG20 |
| CI06 | V | Le vendeur qui suit un client (SUIVRE) et le vendeur programmé pour le visiter (PROGRAMMER) sont affectés au territoire du client. | SUIVRE, PROGRAMMER, AFFECTER, RATTACHER | RG09 |
| CI07 | V | Une commande fait l'objet d'au plus deux visites après-vente, réalisées par le vendeur ayant pris la commande, auprès du client de la commande, après la livraison effective. | SUIVI_APRES_VENTE, CONCLURE, ETABLIR, CONCERNER | RG20 |
| CI08 | V | Une commande n'est facturée que si elle est livrée (date de livraison effective renseignée). | FACTURER | RG17 |
| CI09 | V | Valeurs : 0 ≤ taux_remise < 100 ; montants ≥ 0 ; acompte ≤ total à payer ; date_livraison_prevue ≥ date_commande ; une semaine commence un lundi. | COMMANDE, SEMAINE | RG23 |

## Données calculées (non mémorisées)

| Code | Libellé | Règle de calcul | Règles |
|----------------------|----------------------------------------|----------------------------------------|----------|
| `total_options` | Total des options (DH) | Σ prix_option_applique des options de la commande | RG23 |
| `total_commande` | Total (DH) | prix_vehicule_ttc + total_options | RG23 |
| `montant_remise` | Montant de la remise (DH) | total_commande × taux_remise / 100 | RG23 |
| `total_a_payer` | Total à payer (DH) | total_commande − montant_remise − montant_reprise | RG23 |
| `solde` | Solde (DH) | total_a_payer − montant_acompte | RG23 |
| `date_premiere_visite` | Date de première visite du client | min(date_visite) des rapports concernant le client |  |
| `date_derniere_visite` | Date de dernière visite du client | max(date_visite) des rapports concernant le client |  |
| `vehicules_achetes` | Véhicules achetés (modèle, date) | commandes livrées conclues lors de visites du client |  |
| `echeance_visite_av1` | Échéance de la 1re visite après-vente | date_livraison_effective + 3 mois | RG20 |
| `echeance_visite_av2` | Échéance de la 2e visite après-vente | date_livraison_effective + 3 ans | RG20 |
| `ca_vendeur_periode` | Chiffre d'affaires d'un vendeur sur une période | Σ total_a_payer des commandes conclues par le vendeur sur la période | RG06, RG07 |
