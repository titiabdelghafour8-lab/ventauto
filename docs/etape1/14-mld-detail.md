# L14 — Description exhaustive du MLD

## 14.1 Lecture des 26 tables

Les 23 entités du MCD donnent chacune une table. Trois autres tables correspondent aux associations suivantes. PROGRAMMER conserve la répartition hebdomadaire des visites, PROPOSER_COULEUR les teintes disponibles par modèle et COMPORTER les options retenues sur un bon. Les fiches du [MLD en annexe](../generated/futur/mld.md) indiquent les clés primaires (PK), les clés étrangères (FK), le type des colonnes et leur caractère obligatoire.

| Tables | Unité enregistrée et liens à contrôler |
|---|---|
| REGION, TERRITOIRE, CHEF_TERRITOIRE | Une région et un chef par territoire. Les deux références se trouvent dans TERRITOIRE. |
| VENDEUR, VENDEUR_SALARIE, VENDEUR_INDEPENDANT | Une fiche commune et une fiche de statut. Le numéro du vendeur sert à la fois de PK et de FK dans chaque sous-type. |
| AFFECTATION, CLIENT_PROSPECT | Une période par affectation. La fiche client référence son territoire et, éventuellement, son vendeur. |
| SEMAINE, PROGRAMMER | Un lundi par semaine. Le couple client et lundi identifie la ligne de programmation et détermine le vendeur. |
| RENDEZ_VOUS, RAPPORT_VISITE | Chaque ligne désigne un vendeur et un client. Le rapport peut référencer un rendez-vous et, pour le suivi, une commande. |
| NOTE_FRAIS, LIGNE_FRAIS | La note référence le vendeur, la semaine et le bulletin éventuel. Le couple note et rang identifie la dépense. Le lien au rapport est facultatif. |
| CONSTRUCTEUR, MODELE, OPTION | Le modèle référence le constructeur. Le couple modèle et numéro local identifie l’option. |
| COULEUR, PROPOSER_COULEUR | Le couple modèle et couleur identifie une disponibilité au catalogue. |
| COMMANDE, COMPORTER | Le bon référence le rapport initial, le modèle, les deux teintes et le relevé éventuel. Une ligne d’option est identifiée par la commande, le modèle et le numéro d’option. |
| CONFIRMATION, RELEVE_COMMANDES, FACTURE | Chaque tentative et chaque facture référencent une commande. Le relevé référence le constructeur destinataire. |
| SMIG, BULLETIN_PAIE | La date d’effet identifie un barème. Le bulletin référence le vendeur et, pour un salarié, la date d’effet retenue. |

## 14.2 Contrôles au-delà des références

**Identités composées.** Dans COMPORTER, les colonnes code_modele et num_option forment ensemble une seule référence à OPTION. Si deux modèles proposent une option numéro 3, le numéro seul est ambigu. Il faut aussi comparer le modèle de cette paire à celui du bon. De même, chaque teinte doit appartenir au catalogue du modèle et avoir le bon type.

**Unicité.** Deux commandes ne peuvent partager le même rapport initial. Deux factures ne peuvent désigner le même bon. En revanche, deux confirmations peuvent concerner ce bon si le premier envoi échoue. Les couples vendeur et semaine pour les notes, vendeur et mois pour les bulletins, empêchent un double remboursement ou une double paie pour une même période.

**Ordre des écritures.** On crée d’abord le rapport commercial sans référence de suivi, puis la commande avec le numéro de ce rapport. Après livraison, chaque nouvelle visite de suivi référence la commande. Cette séquence permet de distinguer la visite d’origine des visites ultérieures sans créer de dépendance circulaire à la saisie.
