# L13 — Description complète du MCD

## 13.1 Organisation et portefeuille

Le modèle retenu comprend 23 entités, 32 associations et 103 propriétés. Le [dictionnaire du MCD](../generated/futur/mcd.md) précise les identifiants, les cardinalités et les valeurs admises. Il distingue les propriétés enregistrées des quatorze valeurs calculées. Les contraintes CI01 à CI14 complètent cette description.

Chaque territoire dépend d’une région et d’un chef. Un chef peut diriger plusieurs territoires. Le vendeur conserve le même numéro lorsqu’il change de secteur. Chaque affectation relie un vendeur à un territoire pour une période. On clôt la période précédente avant d’ouvrir la suivante, sans chevauchement (CI12). Le statut du vendeur détermine les renseignements complémentaires à conserver, notamment la CNSS pour un salarié et l’ICE pour un indépendant.

Un client ou prospect appartient à un territoire dès la création de sa fiche. Il peut rester sans vendeur attitré. Lorsqu’un vendeur le suit ou le programme, son affectation doit couvrir ce territoire (CI06). Le chef consulte les fiches de ses territoires et répartit les visites de la semaine. La liste conserve le client, la semaine et le vendeur choisi.

## 13.2 De la visite à la facture

La semaine est identifiée par son lundi. Pour une semaine et un client donnés, la programmation désigne au plus un vendeur (CI04). Un rendez-vous peut rester sans suite et une visite peut être spontanée. Si le rapport honore un rendez-vous, les deux documents doivent désigner le même client et le même vendeur (CI14).

Le rapport joue deux rôles distincts. Un rapport de résultat C peut conclure une seule commande. Chaque commande remonte ainsi à son client et à son vendeur. Les rapports après-vente se rattachent à la commande déjà livrée. Il peut y en avoir au plus deux, avec les mêmes interlocuteurs (CI05 et CI07).

Le constructeur fournit des modèles. Chaque modèle définit ses options et les couleurs disponibles. Le numéro d’option n’a de sens que pour son modèle. Le choix des deux teintes respecte leur usage intérieur ou extérieur (CI01 et CI02). Le prix du véhicule appartient à la commande et le prix de chaque option choisie à l’association COMPORTER. Cette distinction préserve les conditions signées lors d’un changement de tarif.

Une commande peut donner lieu à plusieurs tentatives de confirmation, à un seul relevé et à une seule facture. Chaque relevé rassemble des commandes d’un même constructeur (CI03). La livraison effective déclenche la facturation et sert de point de départ aux deux échéances de suivi (CI08).

## 13.3 Dépenses et rémunération

Le vendeur déclare une note par semaine de dépenses. Une ligne se repère par son numéro dans la note et peut justifier une visite du même vendeur. Le contrôle porte à la fois sur la date de chaque dépense et sur le cumul hebdomadaire des frais de restaurant (CI10 et CI11).

Le bulletin mensuel rassemble les notes remboursées. Une note reste sans bulletin jusqu’au remboursement. Le bulletin d’un salarié désigne le barème du SMIG applicable à la clôture. Celui d’un indépendant ne comporte pas cette référence (CI13). Le taux appliqué et les montants arrêtés permettent de relire la paie après un changement de taux.
