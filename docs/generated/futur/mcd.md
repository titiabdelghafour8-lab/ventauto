<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# Dictionnaire des données — MCD — solution future

Modèle conceptuel des données actualisé pour le système informatisé (livrable L8). Il reprend le MCD actuel et lève ses limites (L4 §4.7) selon les choix d'orientation (L6) : régions, historique des affectations, notes de frais qualifiées, rendez-vous, cycle de vie et confirmation des commandes, factures et bulletins de paie figés, SMIG daté, consentement des prospects.

## Entités (23)

| Entité | Libellé | Identifiant | Description | Règles / hypothèses |
|---------------------|----------------------------------------|-------------------|----------------------------------------|----------------------------------------|
| `REGION` | Région | code_region | Région commerciale regroupant des territoires. | RG37 |
| `TERRITOIRE` | Territoire de vente | code_territoire |  | RG01 |
| `CHEF_TERRITOIRE` | Chef de territoire | num_chef |  | RG02 |
| `VENDEUR` | Vendeur (représentant) | num_vendeur |  | RG04, RG05, H10 |
| `VENDEUR_SALARIE` | Vendeur salarié | hérité de `VENDEUR` |  | RG06 |
| `VENDEUR_INDEPENDANT` | Vendeur indépendant multicarte | hérité de `VENDEUR` |  | RG07 |
| `AFFECTATION` | Affectation d'un vendeur à un territoire | num_affectation | Période pendant laquelle un vendeur appartient à l'équipe d'un territoire. | RG31 |
| `CLIENT_PROSPECT` | Client-prospect | num_client |  | RG38, H02, H04, H05, H28 |
| `SEMAINE` | Semaine | date_lundi |  | H20 |
| `RENDEZ_VOUS` | Rendez-vous | num_rdv |  | RG36, H25 |
| `RAPPORT_VISITE` | Rapport de visite | num_rapport |  | RG10, H11, H23, H24 |
| `NOTE_FRAIS` | Note de frais hebdomadaire | num_note |  | RG28, H24 |
| `LIGNE_FRAIS` | Ligne de frais | num_ligne | Dépense identifiée relativement à sa note de frais. | RG28 |
| `CONSTRUCTEUR` | Constructeur | code_constructeur |  | RG26 |
| `MODELE` | Modèle (type de véhicule) | code_modele |  |  |
| `OPTION` | Option | num_option |  | RG13 |
| `COULEUR` | Couleur | code_couleur |  | H09 |
| `COMMANDE` | Commande | num_commande |  | RG12, RG16, RG23, RG25, RG30, H06, H07, H08, H19 |
| `CONFIRMATION` | Confirmation de commande | num_confirmation |  | RG35 |
| `RELEVE_COMMANDES` | Relevé de commandes | num_releve |  | RG17, H14 |
| `FACTURE` | Facture | num_facture |  | RG17, RG34, H15, H26 |
| `SMIG` | Valeur du SMIG | date_effet_smig |  | RG32 |
| `BULLETIN_PAIE` | Bulletin de paie | num_bulletin |  | RG33 |

## Associations (32)

| Association | Libellé | Rôles (cardinalités) | Propriétés | Règles / hypothèses |
|--------------------|------------------------------|----------------------------------------|--------------------|-------------------|
| `APPARTENIR` | appartient à | TERRITOIRE (1,1) ; REGION (1,n) |  | RG37 |
| `RESPONSABLE` | est responsable de | CHEF_TERRITOIRE (1,n) ; TERRITOIRE (1,1) |  | RG02 |
| `AFFECTER` | concerne le vendeur | AFFECTATION (1,1) ; VENDEUR (1,n) |  | RG31 |
| `SUR_TERRITOIRE` | porte sur le territoire | AFFECTATION (1,1) ; TERRITOIRE (0,n) |  | RG04, RG31 |
| `RATTACHER` | est rattaché à | CLIENT_PROSPECT (1,1) ; TERRITOIRE (0,n) |  | H02 |
| `SUIVRE` | est suivi par | CLIENT_PROSPECT (0,1) ; VENDEUR (0,n) |  | H03 |
| `PROGRAMMER` | est programmé pour visite | VENDEUR (0,n) ; CLIENT_PROSPECT (0,n) ; SEMAINE (0,n) | score_priorite | RG09, H27 |
| `PRENDRE_RDV` | prend | VENDEUR (0,n) ; RENDEZ_VOUS (1,1) |  | RG36 |
| `RDV_AVEC` | est pris avec | RENDEZ_VOUS (1,1) ; CLIENT_PROSPECT (0,n) |  | RG36 |
| `HONORER` | honore | RAPPORT_VISITE (0,1) ; RENDEZ_VOUS (0,1) |  | RG36 |
| `ETABLIR` | établit | VENDEUR (0,n) ; RAPPORT_VISITE (1,1) |  | H11 |
| `CONCERNER` | concerne | RAPPORT_VISITE (1,1) ; CLIENT_PROSPECT (0,n) |  | H11 |
| `DECLARER` | déclare | VENDEUR (0,n) ; NOTE_FRAIS (1,1) |  | RG28 |
| `NOTE_DE_LA_SEMAINE` | couvre la semaine | NOTE_FRAIS (1,1) ; SEMAINE (0,n) |  | RG28 |
| `COMPOSER` | se compose de | NOTE_FRAIS (1,n) ; LIGNE_FRAIS (1,1 R) |  | RG28 |
| `JUSTIFIER` | se rapporte à | LIGNE_FRAIS (0,1) ; RAPPORT_VISITE (0,n) |  | RG28 |
| `FABRIQUER` | est fabriqué par | MODELE (1,1) ; CONSTRUCTEUR (1,n) |  | RG26, H16 |
| `PROPOSER_OPTION` | propose | MODELE (0,n) ; OPTION (1,1 R) |  | RG13 |
| `PROPOSER_COULEUR` | est disponible en | MODELE (1,n) ; COULEUR (1,n) |  | H09 |
| `CONCLURE` | conclut | RAPPORT_VISITE (0,1) ; COMMANDE (1,1) |  | RG12, H06, H23 |
| `PORTER_SUR` | porte sur | COMMANDE (1,1) ; MODELE (0,n) |  | RG25 |
| `TEINTE_EXTERIEURE` | a pour couleur extérieure | COMMANDE (1,1) ; COULEUR (0,n) |  | RG25 |
| `TEINTE_INTERIEURE` | a pour couleur intérieure | COMMANDE (1,1) ; COULEUR (0,n) |  | RG25 |
| `COMPORTER` | comporte | COMMANDE (0,n) ; OPTION (0,n) | prix_option_applique | RG12, RG23, H08 |
| `CONFIRMER` | confirme | CONFIRMATION (1,1) ; COMMANDE (0,n) |  | RG35 |
| `FIGURER` | figure sur | COMMANDE (0,1) ; RELEVE_COMMANDES (1,n) |  | RG17, H14 |
| `ADRESSER` | est adressé à | RELEVE_COMMANDES (1,1) ; CONSTRUCTEUR (0,n) |  | RG17, H14 |
| `FACTURER` | facture | FACTURE (1,1) ; COMMANDE (0,1) |  | RG17, RG34, H15 |
| `SUIVI_APRES_VENTE` | assure le suivi après-vente de | RAPPORT_VISITE (0,1) ; COMMANDE (0,n) |  | RG20, H13 |
| `PAYER` | rémunère | BULLETIN_PAIE (1,1) ; VENDEUR (0,n) |  | RG33 |
| `APPLIQUER_SMIG` | applique le SMIG | BULLETIN_PAIE (0,1) ; SMIG (0,n) |  | RG06, RG32 |
| `REMBOURSER` | est remboursée par | NOTE_FRAIS (0,1) ; BULLETIN_PAIE (0,n) |  | RG33 |

## Spécialisations

| Sur-type | Sous-types | Contrainte | Règles |
|--------|------------------------------------|----------|------|
| VENDEUR | VENDEUR_SALARIE, VENDEUR_INDEPENDANT | XT | RG05 |

## Propriétés (106)

| Code | Libellé | Type | Porteur | Id. | Oblig. | Remarque |
|--------------------------|----------------------------------------|----------------------------------------|-------------------|---|------|---------------------------------|
| `code_region` | Code région | Texte(10) | REGION | ✔ | ✔ |  |
| `nom_region` | Nom de la région | Texte(60) | REGION |  | ✔ |  |
| `code_territoire` | Code territoire | Texte(10) | TERRITOIRE | ✔ | ✔ |  |
| `nom_territoire` | Nom du territoire | Texte(60) | TERRITOIRE |  | ✔ |  |
| `num_chef` | Numéro du chef de territoire | Entier | CHEF_TERRITOIRE | ✔ | ✔ |  |
| `nom_chef` | Nom | Texte(60) | CHEF_TERRITOIRE |  | ✔ |  |
| `prenom_chef` | Prénom | Texte(60) | CHEF_TERRITOIRE |  | ✔ |  |
| `tel_chef` | Téléphone | Texte(20) | CHEF_TERRITOIRE |  | ✔ |  |
| `email_chef` | Courriel | Texte(100) | CHEF_TERRITOIRE |  | ✔ |  |
| `num_vendeur` | Numéro du représentant | Entier | VENDEUR | ✔ | ✔ |  |
| `nom_vendeur` | Nom | Texte(60) | VENDEUR |  | ✔ |  |
| `prenom_vendeur` | Prénom | Texte(60) | VENDEUR |  | ✔ |  |
| `adresse_vendeur` | Adresse | Texte(200) | VENDEUR |  | ✔ |  |
| `tel_vendeur` | Téléphone | Texte(20) | VENDEUR |  | ✔ |  |
| `email_vendeur` | Courriel | Texte(100) | VENDEUR |  | ✔ |  |
| `taux_commission` | Taux de commission en vigueur (%) | Décimal(5,2) | VENDEUR |  | ✔ |  |
| `num_cnss` | Numéro d'immatriculation CNSS | Texte(20) | VENDEUR_SALARIE |  | ✔ |  |
| `date_embauche` | Date d'embauche | Date | VENDEUR_SALARIE |  | ✔ |  |
| `ice_independant` | Identifiant commun de l'entreprise (ICE) | Texte(15) | VENDEUR_INDEPENDANT |  | ✔ |  |
| `date_debut_contrat` | Date de début du contrat d'agent | Date | VENDEUR_INDEPENDANT |  | ✔ |  |
| `num_affectation` | Numéro d'affectation | Entier | AFFECTATION | ✔ | ✔ |  |
| `date_debut_affectation` | Date de début | Date | AFFECTATION |  | ✔ |  |
| `date_fin_affectation` | Date de fin | Date | AFFECTATION |  |  | Vide pour l'affectation en cours. |
| `num_client` | Numéro client | Entier | CLIENT_PROSPECT | ✔ | ✔ |  |
| `civilite` | Civilité | Énuméré{M, MME, MLLE} | CLIENT_PROSPECT |  |  |  |
| `nom_client` | Nom ou raison sociale | Texte(100) | CLIENT_PROSPECT |  | ✔ |  |
| `prenom_client` | Prénom | Texte(60) | CLIENT_PROSPECT |  |  |  |
| `type_client` | Type de client | Énuméré{PARTICULIER, SOCIETE} | CLIENT_PROSPECT |  | ✔ |  |
| `profession` | Profession | Texte(60) | CLIENT_PROSPECT |  |  |  |
| `adresse_client` | Adresse | Texte(200) | CLIENT_PROSPECT |  | ✔ |  |
| `ville_client` | Ville | Texte(60) | CLIENT_PROSPECT |  | ✔ |  |
| `tel_client` | Téléphone | Texte(20) | CLIENT_PROSPECT |  |  |  |
| `email_client` | Courriel | Texte(100) | CLIENT_PROSPECT |  |  |  |
| `consentement_prospection` | Consentement au démarchage | Booléen | CLIENT_PROSPECT |  | ✔ |  |
| `date_consentement` | Date du consentement ou du refus | Date | CLIENT_PROSPECT |  |  |  |
| `date_creation_client` | Date de création de la fiche | Date | CLIENT_PROSPECT |  | ✔ |  |
| `date_lundi` | Date du lundi de la semaine | Date | SEMAINE | ✔ | ✔ |  |
| `num_rdv` | Numéro de rendez-vous | Entier | RENDEZ_VOUS | ✔ | ✔ |  |
| `date_rdv` | Date du rendez-vous | Date | RENDEZ_VOUS |  | ✔ |  |
| `heure_rdv` | Heure (HH:MM) | Texte(5) | RENDEZ_VOUS |  | ✔ |  |
| `objet_rdv` | Objet | Texte(100) | RENDEZ_VOUS |  |  |  |
| `num_rapport` | Numéro du rapport | Entier | RAPPORT_VISITE | ✔ | ✔ |  |
| `date_visite` | Date de la visite | Date | RAPPORT_VISITE |  | ✔ |  |
| `type_visite` | Type de visite | Énuméré{PROSPECTION, APRES_VENTE} | RAPPORT_VISITE |  | ✔ |  |
| `resultat_visite` | Résultat de la visite | Énuméré{C, E, R, N, D} | RAPPORT_VISITE |  | ✔ |  |
| `commentaire_visite` | Commentaire | Texte long | RAPPORT_VISITE |  |  |  |
| `date_saisie_rapport` | Date de saisie | Date | RAPPORT_VISITE |  | ✔ |  |
| `date_validation_rapport` | Date de validation par le chef | Date | RAPPORT_VISITE |  |  |  |
| `num_note` | Numéro de note de frais | Entier | NOTE_FRAIS | ✔ | ✔ |  |
| `statut_note` | État | Énuméré{SAISIE, VALIDEE, REMBOURSEE} | NOTE_FRAIS |  | ✔ |  |
| `date_validation_note` | Date de validation par le chef | Date | NOTE_FRAIS |  |  |  |
| `num_ligne` | Numéro de ligne dans la note | Entier | LIGNE_FRAIS | ✔ | ✔ |  |
| `date_frais` | Date de la dépense | Date | LIGNE_FRAIS |  | ✔ |  |
| `nature_frais` | Nature | Énuméré{DEPLACEMENT, RESTAURANT} | LIGNE_FRAIS |  | ✔ |  |
| `montant_frais` | Montant (DH) | Décimal(8,2) | LIGNE_FRAIS |  | ✔ |  |
| `justificatif_frais` | Justificatif fourni | Booléen | LIGNE_FRAIS |  | ✔ |  |
| `code_constructeur` | Code constructeur | Texte(10) | CONSTRUCTEUR | ✔ | ✔ |  |
| `nom_constructeur` | Nom | Texte(60) | CONSTRUCTEUR |  | ✔ |  |
| `pays_constructeur` | Pays | Texte(60) | CONSTRUCTEUR |  | ✔ |  |
| `adresse_constructeur` | Adresse | Texte(200) | CONSTRUCTEUR |  | ✔ |  |
| `email_constructeur` | Courriel d'envoi des relevés | Texte(100) | CONSTRUCTEUR |  | ✔ |  |
| `code_modele` | Code modèle | Texte(10) | MODELE | ✔ | ✔ |  |
| `lib_modele` | Désignation du modèle | Texte(60) | MODELE |  | ✔ |  |
| `prix_catalogue_ttc` | Prix catalogue TTC (DH) | Décimal(12,2) | MODELE |  | ✔ |  |
| `num_option` | Numéro d'option dans le modèle | Entier | OPTION | ✔ | ✔ |  |
| `lib_option` | Désignation de l'option | Texte(80) | OPTION |  | ✔ |  |
| `prix_option_ttc` | Prix catalogue TTC (DH) | Décimal(10,2) | OPTION |  | ✔ |  |
| `code_couleur` | Code couleur | Texte(10) | COULEUR | ✔ | ✔ |  |
| `lib_couleur` | Libellé | Texte(40) | COULEUR |  | ✔ |  |
| `type_couleur` | Type | Énuméré{EXTERIEURE, INTERIEURE} | COULEUR |  | ✔ |  |
| `num_commande` | Numéro de commande | Entier | COMMANDE | ✔ | ✔ |  |
| `date_commande` | Date de la commande | Date | COMMANDE |  | ✔ |  |
| `annee_vehicule` | Année (millésime) du véhicule | Entier | COMMANDE |  | ✔ |  |
| `prix_vehicule_ttc` | Prix du véhicule TTC appliqué (DH) | Décimal(12,2) | COMMANDE |  | ✔ |  |
| `taux_remise` | Taux de remise (%) | Décimal(5,2) | COMMANDE |  |  |  |
| `lib_reprise` | Véhicule repris | Texte(100) | COMMANDE |  |  |  |
| `montant_reprise` | Montant de la reprise (DH) | Décimal(12,2) | COMMANDE |  |  |  |
| `montant_acompte` | Acompte versé (DH) | Décimal(12,2) | COMMANDE |  |  |  |
| `mode_paiement` | Mode de paiement | Énuméré{COMPTANT, CREDIT, LEASING} | COMMANDE |  | ✔ |  |
| `date_livraison_prevue` | Date de livraison prévue | Date | COMMANDE |  | ✔ |  |
| `date_livraison_effective` | Date de livraison effective | Date | COMMANDE |  |  |  |
| `statut_commande` | État | Énuméré{SAISIE, VALIDEE, TRANSMISE, LIVREE, FACTUREE, ANNULEE} | COMMANDE |  | ✔ |  |
| `date_validation_commande` | Date de validation par le chef | Date | COMMANDE |  |  |  |
| `num_confirmation` | Numéro d'envoi | Entier | CONFIRMATION | ✔ | ✔ |  |
| `date_envoi_confirmation` | Date d'envoi | Date | CONFIRMATION |  | ✔ |  |
| `canal_confirmation` | Canal | Énuméré{EMAIL, SMS, COURRIER} | CONFIRMATION |  | ✔ |  |
| `statut_confirmation` | Statut | Énuméré{ENVOYEE, ECHEC} | CONFIRMATION |  | ✔ |  |
| `num_releve` | Numéro du relevé | Entier | RELEVE_COMMANDES | ✔ | ✔ |  |
| `date_releve` | Date d'émission | Date | RELEVE_COMMANDES |  | ✔ |  |
| `num_facture` | Numéro de facture (séquence sans trou) | Entier | FACTURE | ✔ | ✔ |  |
| `date_facture` | Date de facture | Date | FACTURE |  | ✔ |  |
| `montant_ht` | Montant HT (DH) | Décimal(12,2) | FACTURE |  | ✔ |  |
| `taux_tva` | Taux de TVA (%) | Décimal(5,2) | FACTURE |  | ✔ |  |
| `montant_tva` | Montant TVA (DH) | Décimal(12,2) | FACTURE |  | ✔ |  |
| `montant_ttc` | Montant TTC (DH) | Décimal(12,2) | FACTURE |  | ✔ |  |
| `date_effet_smig` | Date d'effet | Date | SMIG | ✔ | ✔ |  |
| `montant_smig_mensuel` | Montant mensuel (DH) | Décimal(10,2) | SMIG |  | ✔ |  |
| `num_bulletin` | Numéro de bulletin | Entier | BULLETIN_PAIE | ✔ | ✔ |  |
| `mois_paie` | Mois (1er jour) | Date | BULLETIN_PAIE |  | ✔ |  |
| `taux_commission_applique` | Taux de commission appliqué (%) | Décimal(5,2) | BULLETIN_PAIE |  | ✔ |  |
| `ca_realise` | Chiffre d'affaires du mois (DH) | Décimal(14,2) | BULLETIN_PAIE |  | ✔ |  |
| `montant_commission` | Commission (DH) | Décimal(12,2) | BULLETIN_PAIE |  | ✔ |  |
| `montant_frais_rembourses` | Frais remboursés (DH) | Décimal(10,2) | BULLETIN_PAIE |  | ✔ |  |
| `date_cloture` | Date de clôture | Date | BULLETIN_PAIE |  | ✔ |  |
| `score_priorite` | Score proposé lors de la présélection | Décimal(5,2) | PROGRAMMER |  |  |  |
| `prix_option_applique` | Prix de l'option appliqué (DH) | Décimal(10,2) | COMPORTER |  | ✔ |  |

## Contraintes d'intégrité

| Code | Type | Description | Objets | Règles |
|----|----|----------------------------------------|----------------------------------------|----------------------|
| CI01 | I | Les options d'une commande appartiennent au modèle commandé. | COMPORTER, PROPOSER_OPTION, PORTER_SUR | RG13 |
| CI02 | I | Les couleurs d'une commande sont proposées pour le modèle commandé ; extérieure de type EXTERIEURE, intérieure de type INTERIEURE. | TEINTE_EXTERIEURE, TEINTE_INTERIEURE, PROPOSER_COULEUR, PORTER_SUR | RG25 |
| CI03 | I | Un relevé ne contient que des commandes de modèles du constructeur destinataire. | FIGURER, ADRESSER, PORTER_SUR, FABRIQUER | RG17 |
| CI04 | CIF | Sur PROGRAMMER, (CLIENT_PROSPECT, SEMAINE) → VENDEUR : une semaine donnée, un client ne figure que sur la liste d'un seul vendeur. | PROGRAMMER, CLIENT_PROSPECT, SEMAINE | RG09 |
| CI05 | V | Un rapport qui conclut une commande a pour résultat C ; un rapport de type APRES_VENTE assure le suivi d'une commande et réciproquement. | CONCLURE, SUIVI_APRES_VENTE, RAPPORT_VISITE | RG10, RG20 |
| CI06 | V | Le vendeur qui suit un client ou qui est programmé pour le visiter a une affectation en cours sur le territoire du client. | SUIVRE, PROGRAMMER, AFFECTER, SUR_TERRITOIRE, RATTACHER | RG09, RG31 |
| CI07 | V | Au plus deux visites après-vente par commande, réalisées par le vendeur de la commande auprès de son client, après la livraison effective. | SUIVI_APRES_VENTE, CONCLURE, ETABLIR, CONCERNER | RG20 |
| CI08 | V | Une commande n'est facturée que livrée ; les états suivent l'ordre saisie → validée → transmise → livrée → facturée ; l'annulation n'est possible qu'avant transmission. | FACTURER, FIGURER, COMMANDE | RG17, RG30 |
| CI09 | V | Valeurs : 0 ≤ taux_remise < 100 ; montants ≥ 0 ; acompte ≤ total à payer ; livraison prévue ≥ date de commande ; une semaine commence un lundi ; montant_ttc = montant_ht + montant_tva. | COMMANDE, SEMAINE, FACTURE | RG23, RG34 |
| CI10 | V | Une seule note de frais par vendeur et par semaine ; ses lignes sont datées dans la semaine et ne se rapportent qu'à des rapports du même vendeur. | DECLARER, NOTE_DE_LA_SEMAINE, JUSTIFIER, NOTE_FRAIS, LIGNE_FRAIS | RG28 |
| CI11 | V | Le total des lignes de nature RESTAURANT d'une note de frais est au plus 750 DH. | LIGNE_FRAIS | RG29, RG18 |
| CI12 | V | Les affectations d'un même vendeur ne se chevauchent pas ; une seule est en cours. | AFFECTATION | RG31 |
| CI13 | V | Un seul bulletin par vendeur et par mois ; un bulletin applique le SMIG en vigueur si et seulement si le vendeur est salarié. | PAYER, APPLIQUER_SMIG, BULLETIN_PAIE | RG06, RG07, RG32, RG33 |
| CI14 | V | Un rendez-vous n'est honoré que par un rapport du même vendeur, auprès du même client. | HONORER, PRENDRE_RDV, RDV_AVEC, ETABLIR, CONCERNER | RG36 |

## Données calculées (non mémorisées)

| Code | Libellé | Règle de calcul | Règles |
|----------------------------|-------------------------------------|----------------------------------------|----------|
| `total_options` | Total des options (DH) | Σ prix_option_applique des options de la commande | RG23 |
| `total_commande` | Total (DH) | prix_vehicule_ttc + total_options | RG23 |
| `montant_remise` | Montant de la remise (DH) | total_commande × taux_remise / 100 | RG23 |
| `total_a_payer` | Total à payer (DH) | total_commande − montant_remise − montant_reprise | RG23 |
| `solde` | Solde (DH) | total_a_payer − montant_acompte | RG23 |
| `date_premiere_visite` | Date de première visite | min(date_visite) des rapports du client |  |
| `date_derniere_visite` | Date de dernière visite | max(date_visite) des rapports du client |  |
| `vehicules_achetes` | Véhicules achetés | commandes livrées conclues avec le client |  |
| `echeance_visite_av1` | Échéance de la 1re visite après-vente | date_livraison_effective + 3 mois | RG20 |
| `echeance_visite_av2` | Échéance de la 2e visite après-vente | date_livraison_effective + 3 ans | RG20 |
| `total_restaurant_note` | Total restaurant d'une note (DH) | Σ montant_frais des lignes RESTAURANT de la note | RG28 |
| `fixe_bulletin` | Fixe du bulletin (DH) | montant_smig_mensuel du SMIG appliqué (0 pour un indépendant) | RG06, RG07 |
| `net_bulletin` | Total versé (DH) | fixe_bulletin + montant_commission + montant_frais_rembourses | RG33 |
| `territoire_courant_vendeur` | Territoire actuel d'un vendeur | territoire de l'affectation sans date de fin | RG31 |
| `score_prospect` | Score de priorité d'un prospect | pondération explicable : récence de la dernière visite, dernier résultat (E, R, D favorables), véhicules achetés, type SOCIETE, consentement | RG38 |
