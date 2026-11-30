<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# MLD — solution future

Notation : clé primaire en **gras**, clé étrangère préfixée par `#`. 26 tables dérivées du MCD par les règles de passage R1 à R5.

## Schéma relationnel

- **REGION** (**code_region**, nom_region)
- **TERRITOIRE** (**code_territoire**, nom_territoire, #code_region, #num_chef)
- **CHEF_TERRITOIRE** (**num_chef**, nom_chef, prenom_chef, tel_chef, email_chef)
- **VENDEUR** (**num_vendeur**, nom_vendeur, prenom_vendeur, adresse_vendeur, tel_vendeur, email_vendeur, taux_commission)
- **VENDEUR_SALARIE** (**#num_vendeur**, num_cnss, date_embauche)
- **VENDEUR_INDEPENDANT** (**#num_vendeur**, ice_independant, date_debut_contrat)
- **AFFECTATION** (**num_affectation**, date_debut_affectation, date_fin_affectation, #num_vendeur, #code_territoire)
- **CLIENT_PROSPECT** (**num_client**, civilite, nom_client, prenom_client, type_client, profession, adresse_client, ville_client, tel_client, email_client, consentement_prospection, date_consentement, date_creation_client, #code_territoire, #num_vendeur)
- **SEMAINE** (**date_lundi**)
- **RENDEZ_VOUS** (**num_rdv**, date_rdv, heure_rdv, objet_rdv, #num_vendeur, #num_client)
- **RAPPORT_VISITE** (**num_rapport**, date_visite, type_visite, resultat_visite, commentaire_visite, date_saisie_rapport, date_validation_rapport, #num_rdv, #num_vendeur, #num_client, #num_commande)
- **NOTE_FRAIS** (**num_note**, statut_note, date_validation_note, #num_vendeur, #date_lundi, #num_bulletin)
- **LIGNE_FRAIS** (**#num_note**, **num_ligne**, date_frais, nature_frais, montant_frais, justificatif_frais, #num_rapport)
- **CONSTRUCTEUR** (**code_constructeur**, nom_constructeur, pays_constructeur, adresse_constructeur, email_constructeur)
- **MODELE** (**code_modele**, lib_modele, prix_catalogue_ttc, #code_constructeur)
- **OPTION** (**#code_modele**, **num_option**, lib_option, prix_option_ttc)
- **COULEUR** (**code_couleur**, lib_couleur, type_couleur)
- **COMMANDE** (**num_commande**, date_commande, annee_vehicule, prix_vehicule_ttc, taux_remise, lib_reprise, montant_reprise, montant_acompte, mode_paiement, date_livraison_prevue, date_livraison_effective, statut_commande, date_validation_commande, #num_rapport, #code_modele, #code_couleur_teinte_exterieure, #code_couleur_teinte_interieure, #num_releve)
- **CONFIRMATION** (**num_confirmation**, date_envoi_confirmation, canal_confirmation, statut_confirmation, #num_commande)
- **RELEVE_COMMANDES** (**num_releve**, date_releve, #code_constructeur)
- **FACTURE** (**num_facture**, date_facture, montant_ht, taux_tva, montant_tva, montant_ttc, #num_commande)
- **SMIG** (**date_effet_smig**, montant_smig_mensuel)
- **BULLETIN_PAIE** (**num_bulletin**, mois_paie, taux_commission_applique, ca_realise, montant_commission, montant_frais_rembourses, date_cloture, #num_vendeur, #date_effet_smig)
- **PROGRAMMER** (#num_vendeur, **#num_client**, **#date_lundi**, score_priorite)
- **PROPOSER_COULEUR** (**#code_modele**, **#code_couleur**)
- **COMPORTER** (**#num_commande**, **#code_modele**, **#num_option**, prix_option_applique)

## Description des tables

### REGION

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|-------------|---------|---|----|------|-----------|
| `code_region` | Texte(10) | ✔ |  | ✔ | code_region |
| `nom_region` | Texte(60) |  |  | ✔ | nom_region |

### TERRITOIRE

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|-----------------|---------|---|------------------------|------|-----------------------------|
| `code_territoire` | Texte(10) | ✔ |  | ✔ | code_territoire |
| `nom_territoire` | Texte(60) |  |  | ✔ | nom_territoire |
| `code_region` | Texte(10) |  | REGION.code_region | ✔ | APPARTENIR → REGION |
| `num_chef` | Entier |  | CHEF_TERRITOIRE.num_chef | ✔ | RESPONSABLE → CHEF_TERRITOIRE |

### CHEF_TERRITOIRE

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|-------------|----------|---|----|------|-----------|
| `num_chef` | Entier | ✔ |  | ✔ | num_chef |
| `nom_chef` | Texte(60) |  |  | ✔ | nom_chef |
| `prenom_chef` | Texte(60) |  |  | ✔ | prenom_chef |
| `tel_chef` | Texte(20) |  |  | ✔ | tel_chef |
| `email_chef` | Texte(100) |  |  | ✔ | email_chef |

### VENDEUR

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|-----------------|------------|---|----|------|---------------|
| `num_vendeur` | Entier | ✔ |  | ✔ | num_vendeur |
| `nom_vendeur` | Texte(60) |  |  | ✔ | nom_vendeur |
| `prenom_vendeur` | Texte(60) |  |  | ✔ | prenom_vendeur |
| `adresse_vendeur` | Texte(200) |  |  | ✔ | adresse_vendeur |
| `tel_vendeur` | Texte(20) |  |  | ✔ | tel_vendeur |
| `email_vendeur` | Texte(100) |  |  | ✔ | email_vendeur |
| `taux_commission` | Décimal(5,2) |  |  | ✔ | taux_commission |

### VENDEUR_SALARIE

_Origine : sous-type de VENDEUR._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|---------------|---------|---|-------------------|------|------------------------|
| `num_vendeur` | Entier | ✔ | VENDEUR.num_vendeur | ✔ | spécialisation → VENDEUR |
| `num_cnss` | Texte(20) |  |  | ✔ | num_cnss |
| `date_embauche` | Date |  |  | ✔ | date_embauche |

### VENDEUR_INDEPENDANT

_Origine : sous-type de VENDEUR._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|--------------------|---------|---|-------------------|------|------------------------|
| `num_vendeur` | Entier | ✔ | VENDEUR.num_vendeur | ✔ | spécialisation → VENDEUR |
| `ice_independant` | Texte(15) |  |  | ✔ | ice_independant |
| `date_debut_contrat` | Date |  |  | ✔ | date_debut_contrat |

### AFFECTATION

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|------------------------|---------|---|--------------------------|------|---------------------------|
| `num_affectation` | Entier | ✔ |  | ✔ | num_affectation |
| `date_debut_affectation` | Date |  |  | ✔ | date_debut_affectation |
| `date_fin_affectation` | Date |  |  |  | date_fin_affectation |
| `num_vendeur` | Entier |  | VENDEUR.num_vendeur | ✔ | AFFECTER → VENDEUR |
| `code_territoire` | Texte(10) |  | TERRITOIRE.code_territoire | ✔ | SUR_TERRITOIRE → TERRITOIRE |

### CLIENT_PROSPECT

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|--------------------------|-----------------------------|---|--------------------------|------|------------------------|
| `num_client` | Entier | ✔ |  | ✔ | num_client |
| `civilite` | Énuméré{M, MME, MLLE} |  |  |  | civilite |
| `nom_client` | Texte(100) |  |  | ✔ | nom_client |
| `prenom_client` | Texte(60) |  |  |  | prenom_client |
| `type_client` | Énuméré{PARTICULIER, SOCIETE} |  |  | ✔ | type_client |
| `profession` | Texte(60) |  |  |  | profession |
| `adresse_client` | Texte(200) |  |  | ✔ | adresse_client |
| `ville_client` | Texte(60) |  |  | ✔ | ville_client |
| `tel_client` | Texte(20) |  |  |  | tel_client |
| `email_client` | Texte(100) |  |  |  | email_client |
| `consentement_prospection` | Booléen |  |  | ✔ | consentement_prospection |
| `date_consentement` | Date |  |  |  | date_consentement |
| `date_creation_client` | Date |  |  | ✔ | date_creation_client |
| `code_territoire` | Texte(10) |  | TERRITOIRE.code_territoire | ✔ | RATTACHER → TERRITOIRE |
| `num_vendeur` | Entier |  | VENDEUR.num_vendeur |  | SUIVRE → VENDEUR |

### SEMAINE

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|------------|----|---|----|------|----------|
| `date_lundi` | Date | ✔ |  | ✔ | date_lundi |

### RENDEZ_VOUS

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|-------------|----------|---|--------------------------|------|--------------------------|
| `num_rdv` | Entier | ✔ |  | ✔ | num_rdv |
| `date_rdv` | Date |  |  | ✔ | date_rdv |
| `heure_rdv` | Texte(5) |  |  | ✔ | heure_rdv |
| `objet_rdv` | Texte(100) |  |  |  | objet_rdv |
| `num_vendeur` | Entier |  | VENDEUR.num_vendeur | ✔ | PRENDRE_RDV → VENDEUR |
| `num_client` | Entier |  | CLIENT_PROSPECT.num_client | ✔ | RDV_AVEC → CLIENT_PROSPECT |

### RAPPORT_VISITE

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|-------------------------|---------------------------------|---|--------------------------|------|----------------------------|
| `num_rapport` | Entier | ✔ |  | ✔ | num_rapport |
| `date_visite` | Date |  |  | ✔ | date_visite |
| `type_visite` | Énuméré{PROSPECTION, APRES_VENTE} |  |  | ✔ | type_visite |
| `resultat_visite` | Énuméré{C, E, R, N, D} |  |  | ✔ | resultat_visite |
| `commentaire_visite` | Texte long |  |  |  | commentaire_visite |
| `date_saisie_rapport` | Date |  |  | ✔ | date_saisie_rapport |
| `date_validation_rapport` | Date |  |  |  | date_validation_rapport |
| `num_rdv` | Entier |  | RENDEZ_VOUS.num_rdv |  | HONORER → RENDEZ_VOUS |
| `num_vendeur` | Entier |  | VENDEUR.num_vendeur | ✔ | ETABLIR → VENDEUR |
| `num_client` | Entier |  | CLIENT_PROSPECT.num_client | ✔ | CONCERNER → CLIENT_PROSPECT |
| `num_commande` | Entier |  | COMMANDE.num_commande |  | SUIVI_APRES_VENTE → COMMANDE |

Unicité : (num_rdv).

### NOTE_FRAIS

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|----------------------|------------------------------------|---|--------------------------|------|----------------------------|
| `num_note` | Entier | ✔ |  | ✔ | num_note |
| `statut_note` | Énuméré{SAISIE, VALIDEE, REMBOURSEE} |  |  | ✔ | statut_note |
| `date_validation_note` | Date |  |  |  | date_validation_note |
| `num_vendeur` | Entier |  | VENDEUR.num_vendeur | ✔ | DECLARER → VENDEUR |
| `date_lundi` | Date |  | SEMAINE.date_lundi | ✔ | NOTE_DE_LA_SEMAINE → SEMAINE |
| `num_bulletin` | Entier |  | BULLETIN_PAIE.num_bulletin |  | REMBOURSER → BULLETIN_PAIE |

### LIGNE_FRAIS

_Origine : entité identifiée relativement à NOTE_FRAIS._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|--------------------|--------------------------------|---|--------------------------|------|--------------------------|
| `num_note` | Entier | ✔ | NOTE_FRAIS.num_note | ✔ | COMPOSER → NOTE_FRAIS |
| `num_ligne` | Entier | ✔ |  | ✔ | num_ligne |
| `date_frais` | Date |  |  | ✔ | date_frais |
| `nature_frais` | Énuméré{DEPLACEMENT, RESTAURANT} |  |  | ✔ | nature_frais |
| `montant_frais` | Décimal(8,2) |  |  | ✔ | montant_frais |
| `justificatif_frais` | Booléen |  |  | ✔ | justificatif_frais |
| `num_rapport` | Entier |  | RAPPORT_VISITE.num_rapport |  | JUSTIFIER → RAPPORT_VISITE |

### CONSTRUCTEUR

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|----------------------|----------|---|----|------|--------------------|
| `code_constructeur` | Texte(10) | ✔ |  | ✔ | code_constructeur |
| `nom_constructeur` | Texte(60) |  |  | ✔ | nom_constructeur |
| `pays_constructeur` | Texte(60) |  |  | ✔ | pays_constructeur |
| `adresse_constructeur` | Texte(200) |  |  | ✔ | adresse_constructeur |
| `email_constructeur` | Texte(100) |  |  | ✔ | email_constructeur |

### MODELE

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|--------------------|-------------|---|------------------------------|------|------------------------|
| `code_modele` | Texte(10) | ✔ |  | ✔ | code_modele |
| `lib_modele` | Texte(60) |  |  | ✔ | lib_modele |
| `prix_catalogue_ttc` | Décimal(12,2) |  |  | ✔ | prix_catalogue_ttc |
| `code_constructeur` | Texte(10) |  | CONSTRUCTEUR.code_constructeur | ✔ | FABRIQUER → CONSTRUCTEUR |

### OPTION

_Origine : entité identifiée relativement à MODELE._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|-----------------|-------------|---|------------------|------|------------------------|
| `code_modele` | Texte(10) | ✔ | MODELE.code_modele | ✔ | PROPOSER_OPTION → MODELE |
| `num_option` | Entier | ✔ |  | ✔ | num_option |
| `lib_option` | Texte(80) |  |  | ✔ | lib_option |
| `prix_option_ttc` | Décimal(10,2) |  |  | ✔ | prix_option_ttc |

### COULEUR

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|--------------|-------------------------------|---|----|------|------------|
| `code_couleur` | Texte(10) | ✔ |  | ✔ | code_couleur |
| `lib_couleur` | Texte(40) |  |  | ✔ | lib_couleur |
| `type_couleur` | Énuméré{EXTERIEURE, INTERIEURE} |  |  | ✔ | type_couleur |

### COMMANDE

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|--------------------------------|----------------------------------------|---|---------------------------|------|---------------------------|
| `num_commande` | Entier | ✔ |  | ✔ | num_commande |
| `date_commande` | Date |  |  | ✔ | date_commande |
| `annee_vehicule` | Entier |  |  | ✔ | annee_vehicule |
| `prix_vehicule_ttc` | Décimal(12,2) |  |  | ✔ | prix_vehicule_ttc |
| `taux_remise` | Décimal(5,2) |  |  |  | taux_remise |
| `lib_reprise` | Texte(100) |  |  |  | lib_reprise |
| `montant_reprise` | Décimal(12,2) |  |  |  | montant_reprise |
| `montant_acompte` | Décimal(12,2) |  |  |  | montant_acompte |
| `mode_paiement` | Énuméré{COMPTANT, CREDIT, LEASING} |  |  | ✔ | mode_paiement |
| `date_livraison_prevue` | Date |  |  | ✔ | date_livraison_prevue |
| `date_livraison_effective` | Date |  |  |  | date_livraison_effective |
| `statut_commande` | Énuméré{SAISIE, VALIDEE, TRANSMISE, LIVREE, FACTUREE, ANNULEE} |  |  | ✔ | statut_commande |
| `date_validation_commande` | Date |  |  |  | date_validation_commande |
| `num_rapport` | Entier |  | RAPPORT_VISITE.num_rapport | ✔ | CONCLURE → RAPPORT_VISITE |
| `code_modele` | Texte(10) |  | MODELE.code_modele | ✔ | PORTER_SUR → MODELE |
| `code_couleur_teinte_exterieure` | Texte(10) |  | COULEUR.code_couleur | ✔ | TEINTE_EXTERIEURE → COULEUR |
| `code_couleur_teinte_interieure` | Texte(10) |  | COULEUR.code_couleur | ✔ | TEINTE_INTERIEURE → COULEUR |
| `num_releve` | Entier |  | RELEVE_COMMANDES.num_releve |  | FIGURER → RELEVE_COMMANDES |

Unicité : (num_rapport).

### CONFIRMATION

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|-------------------------|-----------------------------|---|---------------------|------|-----------------------|
| `num_confirmation` | Entier | ✔ |  | ✔ | num_confirmation |
| `date_envoi_confirmation` | Date |  |  | ✔ | date_envoi_confirmation |
| `canal_confirmation` | Énuméré{EMAIL, SMS, COURRIER} |  |  | ✔ | canal_confirmation |
| `statut_confirmation` | Énuméré{ENVOYEE, ECHEC} |  |  | ✔ | statut_confirmation |
| `num_commande` | Entier |  | COMMANDE.num_commande | ✔ | CONFIRMER → COMMANDE |

### RELEVE_COMMANDES

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|-------------------|---------|---|------------------------------|------|-----------------------|
| `num_releve` | Entier | ✔ |  | ✔ | num_releve |
| `date_releve` | Date |  |  | ✔ | date_releve |
| `code_constructeur` | Texte(10) |  | CONSTRUCTEUR.code_constructeur | ✔ | ADRESSER → CONSTRUCTEUR |

### FACTURE

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|--------------|-------------|---|---------------------|------|-------------------|
| `num_facture` | Entier | ✔ |  | ✔ | num_facture |
| `date_facture` | Date |  |  | ✔ | date_facture |
| `montant_ht` | Décimal(12,2) |  |  | ✔ | montant_ht |
| `taux_tva` | Décimal(5,2) |  |  | ✔ | taux_tva |
| `montant_tva` | Décimal(12,2) |  |  | ✔ | montant_tva |
| `montant_ttc` | Décimal(12,2) |  |  | ✔ | montant_ttc |
| `num_commande` | Entier |  | COMMANDE.num_commande | ✔ | FACTURER → COMMANDE |

Unicité : (num_commande).

### SMIG

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|----------------------|-------------|---|----|------|--------------------|
| `date_effet_smig` | Date | ✔ |  | ✔ | date_effet_smig |
| `montant_smig_mensuel` | Décimal(10,2) |  |  | ✔ | montant_smig_mensuel |

### BULLETIN_PAIE

_Origine : entité._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|--------------------------|-------------|---|--------------------|------|------------------------|
| `num_bulletin` | Entier | ✔ |  | ✔ | num_bulletin |
| `mois_paie` | Date |  |  | ✔ | mois_paie |
| `taux_commission_applique` | Décimal(5,2) |  |  | ✔ | taux_commission_applique |
| `ca_realise` | Décimal(14,2) |  |  | ✔ | ca_realise |
| `montant_commission` | Décimal(12,2) |  |  | ✔ | montant_commission |
| `montant_frais_rembourses` | Décimal(10,2) |  |  | ✔ | montant_frais_rembourses |
| `date_cloture` | Date |  |  | ✔ | date_cloture |
| `num_vendeur` | Entier |  | VENDEUR.num_vendeur | ✔ | PAYER → VENDEUR |
| `date_effet_smig` | Date |  | SMIG.date_effet_smig |  | APPLIQUER_SMIG → SMIG |

### PROGRAMMER

_Origine : association._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|----------------|------------|---|--------------------------|------|----------------------------|
| `num_vendeur` | Entier |  | VENDEUR.num_vendeur | ✔ | PROGRAMMER → VENDEUR |
| `num_client` | Entier | ✔ | CLIENT_PROSPECT.num_client | ✔ | PROGRAMMER → CLIENT_PROSPECT |
| `date_lundi` | Date | ✔ | SEMAINE.date_lundi | ✔ | PROGRAMMER → SEMAINE |
| `score_priorite` | Décimal(5,2) |  |  |  | score_priorite |

### PROPOSER_COULEUR

_Origine : association._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|--------------|---------|---|--------------------|------|--------------------------|
| `code_modele` | Texte(10) | ✔ | MODELE.code_modele | ✔ | PROPOSER_COULEUR → MODELE |
| `code_couleur` | Texte(10) | ✔ | COULEUR.code_couleur | ✔ | PROPOSER_COULEUR → COULEUR |

### COMPORTER

_Origine : association._

| Colonne | Type | PK | FK → | Oblig. | Origine |
|----------------------|-------------|---|---------------------|------|--------------------|
| `num_commande` | Entier | ✔ | COMMANDE.num_commande | ✔ | COMPORTER → COMMANDE |
| `code_modele` | Texte(10) | ✔ | OPTION.code_modele | ✔ | COMPORTER → OPTION |
| `num_option` | Entier | ✔ | OPTION.num_option | ✔ | COMPORTER → OPTION |
| `prix_option_applique` | Décimal(10,2) |  |  | ✔ | prix_option_applique |
