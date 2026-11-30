<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# Hypothèses complémentaires

| Code | Hypothèse | Justification |
|---|---|---|
| H01 | Un vendeur est affecté à un seul territoire à un instant donné. | L'énoncé parle d'« une équipe de vendeurs » par territoire et le doc. 1 associe un représentant à un territoire. Un multicarte travaille pour d'autres sociétés, pas sur plusieurs territoires de Ventauto. |
| H02 | Un client-prospect est rattaché à un seul territoire, déterminé par son adresse. | Le doc. 4 porte un seul territoire par fiche ; le découpage est géographique. |
| H03 | Un client-prospect est suivi par au plus un vendeur (le « représentant » de sa fiche), appartenant au territoire du client. Un prospect jamais visité n'a pas de représentant. | Le doc. 4 comporte un seul champ « Nom représentant ». |
| H04 | Les dates de première et dernière visite et la liste des véhicules achetés figurant sur la fiche client (doc. 4) sont des données calculées à partir des rapports et des commandes. | Les mémoriser créerait une redondance et un risque d'incohérence ; elles se déduisent sans perte d'information (H05). |
| H05 | Les véhicules achetés recensés sur la fiche client l'ont tous été auprès de Ventauto. | La fiche est alimentée par le double du bon de commande (§3.4). |
| H06 | Toute commande résulte d'une visite dont le résultat est « commande ferme » ; une visite donne lieu à au plus une commande. Le client et le vendeur de la commande sont ceux de la visite. | §3.3 « en cas de commande ferme, le vendeur rédige un bon de commande » ; relier la commande au rapport évite deux associations redondantes vers CLIENT_PROSPECT et VENDEUR. |
| H07 | Les montants dérivés du bon de commande (total, montant de remise, total à payer, solde) sont calculés et non mémorisés. | Ils se déduisent des prix, du taux de remise, de la reprise et de l'acompte (RG23). |
| H08 | Le prix du véhicule et celui de chaque option sont mémorisés sur la commande au moment de la signature, indépendamment du tarif courant. | Les tarifs évoluent (millésimes) alors qu'un bon signé engage les deux parties sur un prix. |
| H09 | Les couleurs forment un référentiel typé (extérieure / intérieure) ; chaque modèle propose une gamme de couleurs. | Le doc. 6 code les couleurs (« Couleur extérieure .... ») et distingue extérieur et intérieur ; toutes les couleurs ne sont pas disponibles pour tous les modèles. |
| H10 | Le taux de commission est propre à chaque vendeur ; il s'applique au chiffre d'affaires TTC des commandes fermes prises par le vendeur dans le mois. | L'énoncé ne fixe pas de taux ; la paie « s'appuie sur les bons de commande » (§3.5), donc sur les commandes prises. Base de calcul à confirmer. |
| H11 | Le rapport de visite porte sur un seul client et est établi par un seul vendeur ; son numéro est unique dans l'entreprise. | Doc. 5 (un N° rapport, un représentant, un N° client). |
| H12 | Dans la situation actuelle, la note de frais est portée par le rapport de visite : un montant et l'indication de la présence d'un justificatif. | Doc. 5. La nature des frais (déplacement / restaurant) n'y figure pas : le plafond de 750 DH de restaurant ne peut donc pas être contrôlé à partir des documents (faiblesse relevée au bilan). |
| H13 | Une visite après-vente porte sur une commande livrée (donc sur un véhicule) ; une commande donne lieu à au plus deux visites après-vente. | §4 (deux visites prévues après livraison) ; le doc. 2 identifie le véhicule (modèle / date). |
| H14 | Un relevé de commandes est adressé à un seul constructeur et ne contient que des commandes de modèles de ce constructeur ; une commande figure sur un seul relevé. | Le relevé sert au constructeur pour l'envoi des véhicules (§3.4). |
| H15 | Une commande donne lieu à une seule facture, émise à la livraison du véhicule. | Une commande porte sur un véhicule ; facturer avant livraison n'est pas l'usage. |
| H16 | Un modèle est fabriqué par un seul constructeur. | Les constructeurs sont des marques distinctes (§1). |
| H17 | Les rendez-vous ne sont pas mémorisés dans la situation actuelle : seul le résultat « R » du rapport de visite en garde la trace. | Aucun document de l'énoncé ne décrit un agenda de rendez-vous. |
| H18 | L'activité commerciale compte environ 200 jours ouvrés de prospection par an et par vendeur. | C'est la seule base qui réconcilie les chiffres clés : 50 vendeurs × 10 visites × 200 jours = 100 000 visites ; à 1 vente pour 25 visites → 4 000 ventes/an (250 jours donneraient 5 000). |
| H19 | La reprise est décrite par un libellé (véhicule repris) et un montant ; Ventauto ne gère pas de stock de véhicules d'occasion dans le domaine étudié. | Le doc. 6 ne porte qu'un montant de reprise. |
| H20 | Une semaine de prospection est identifiée par la date de son lundi. | La liste du doc. 1 couvre une période hebdomadaire « du … au … ». |
| H21 | La date d'« achat » servant au calcul des visites après-vente est la date de livraison effective du véhicule. | §4 « Après livraison, le client est revisité » ; le client ne peut être visité sur un véhicule non livré. |
| H22 | Ventauto travaille avec environ 5 constructeurs. | L'énoncé indique « plusieurs constructeurs étrangers » ; la valeur sert uniquement à la volumétrie. |
| H23 | Le résultat commercial (C, E, R, N, D) s'applique aussi aux visites après-vente : une visite après-vente peut aboutir à une nouvelle commande (réachat), à une demande d'essai, etc. | Le même rapport de visite (doc. 5) est utilisé pour les deux types de visite, et l'après-vente vise la fidélisation : interdire une commande lors d'une visite après-vente ferait perdre l'origine des réachats. |
