<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# Règles de gestion

| Code | Règle | Nature | Source | Prise en compte |
|---|---|---|---|---|
| RG01 | La région de Casablanca-Settat est découpée en 20 territoires de vente. | Données | §2 | actuel:TERRITOIRE |
| RG02 | Chaque territoire est placé sous la responsabilité d'un seul chef de territoire ; un chef de territoire est responsable de 5 territoires. | Données | §1, §2 | actuel:CHEF_TERRITOIRE, actuel:RESPONSABLE |
| RG03 | Le service marketing regroupe l'ensemble des chefs de territoire. | Organisation | §2 |  |
| RG04 | Sur chaque territoire opère une équipe de vendeurs. | Données | §2 | actuel:VENDEUR, actuel:AFFECTER |
| RG05 | Un vendeur est soit salarié de la société, soit indépendant multicarte (travaillant aussi pour d'autres sociétés). | Données | §2 | actuel:VENDEUR, actuel:spécialisation VENDEUR |
| RG06 | Un vendeur salarié perçoit un fixe égal au SMIG et une commission sur le chiffre d'affaires réalisé. | Données | §2 Rémunération | actuel:VENDEUR_SALARIE, actuel:ca_vendeur_periode |
| RG07 | Un vendeur indépendant multicarte est rémunéré uniquement à la commission. | Données | §2 Rémunération | actuel:VENDEUR_INDEPENDANT, actuel:ca_vendeur_periode |
| RG08 | Les frais de tous les vendeurs sont remboursés de la même manière, sur note de frais accompagnée du rapport de visite. | Traitements | §2 Rémunération |  |
| RG09 | Chaque semaine, le chef de territoire établit pour chaque vendeur la liste des clients et prospects à visiter, extraite du fichier général clients-prospects. | Données | §3.1, doc. 1 | actuel:PROGRAMMER, actuel:CI06 |
| RG10 | Toute visite donne lieu à un rapport de visite mentionnant le résultat : commande ferme (C), demande d'essai (E), nouveau rendez-vous (R), envoi de documentation (D) ou refus (N). | Données | §3.2, doc. 5 | actuel:RAPPORT_VISITE, actuel:CI04, actuel:CI05 |
| RG11 | Le rapport de visite est établi en 2 exemplaires (vendeur, service marketing). | Organisation | §3.2 |  |
| RG12 | En cas de commande ferme, le vendeur rédige un bon de commande précisant notamment le modèle, les couleurs et les options ; il est signé par le client et établi en 3 exemplaires (client, vendeur, service marketing). | Données | §3.3, doc. 6 | actuel:COMMANDE, actuel:CONCLURE, actuel:COMPORTER |
| RG13 | Chaque modèle propose une dizaine d'options ; chaque option est propre à un seul modèle. | Données | §1 | actuel:OPTION, actuel:PROPOSER_OPTION, actuel:CI01 |
| RG14 | Chaque jour, le chef de territoire traite les rapports de visite : la fiche client-prospect est mise à jour ; en cas de commande, un double du bon de commande est rangé avec la fiche. | Traitements | §3.4 |  |
| RG15 | Les demandes d'essai et de documentation sont traitées par le chef de territoire et sont hors du périmètre de l'étude. | Organisation | §3.4 |  |
| RG16 | Après vérification, les commandes sont transmises au service vente qui met à jour l'échéancier des véhicules à livrer. | Données | §3.4 | actuel:COMMANDE |
| RG17 | Deux fois par semaine, un relevé de commandes est adressé au constructeur pour l'envoi des véhicules, et les factures sont élaborées. | Données | §3.4 | actuel:RELEVE_COMMANDES, actuel:FACTURE, actuel:FIGURER, actuel:ADRESSER, actuel:FACTURER, actuel:CI03, actuel:CI08 |
| RG18 | Chaque semaine, les vendeurs transmettent leurs notes de frais (déplacements, restaurant) ; les frais de restaurant sont plafonnés à 750 DH par semaine. | Traitements | §3.5, doc. 5 |  |
| RG19 | Après vérification par le chef de territoire, les notes de frais sont remboursées mensuellement par la comptabilité, avec les commissions et salaires calculés à partir des bons de commande. | Traitements | §3.5 |  |
| RG20 | Après livraison, le client est revisité par le vendeur concerné : une première visite dans les 3 mois suivant l'achat, une seconde 3 ans après l'achat. | Données | §4 | actuel:SUIVI_APRES_VENTE, actuel:CI04, actuel:CI05, actuel:CI07, actuel:echeance_visite_av1, actuel:echeance_visite_av2 |
| RG21 | Chaque mois, la liste des visites après-vente à effectuer est éditée et remise aux vendeurs concernés. | Traitements | §4, doc. 2 |  |
| RG22 | Les rapports de visite après-vente donnent lieu à un état mensuel de suivi après-vente. | Traitements | §4 |  |
| RG23 | Le bon de commande indique le prix TTC du véhicule, le prix des options, le total, une remise (taux) et/ou une reprise, le total à payer, l'acompte, le solde, la date de livraison prévue et le mode de paiement (comptant, crédit ou leasing). | Données | doc. 6 | actuel:COMMANDE, actuel:COMPORTER, actuel:CI09, actuel:total_options, actuel:total_commande, actuel:montant_remise, actuel:total_a_payer, actuel:solde |
| RG24 | Le vendeur peut prendre un rendez-vous préalable (notamment pour les sociétés) ou visiter directement le client. | Organisation | §3.2 |  |
| RG25 | Une commande porte sur un seul véhicule d'un modèle donné, avec une couleur extérieure et une couleur intérieure. | Données | §3.3, doc. 6 | actuel:COMMANDE, actuel:PORTER_SUR, actuel:TEINTE_EXTERIEURE, actuel:TEINTE_INTERIEURE, actuel:CI02 |
| RG26 | Ventauto distribue les véhicules de plusieurs constructeurs étrangers ; chaque modèle est celui d'un constructeur. | Données | §1 | actuel:CONSTRUCTEUR, actuel:FABRIQUER |
