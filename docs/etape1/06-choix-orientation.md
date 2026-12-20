# L6 — Choix d'orientation

Nous proposons de conserver les services et le découpage territorial de Ventauto. Le principal changement concerne la saisie des visites. Le vendeur dispose déjà du rapport et des justificatifs. En les enregistrant ensemble, il évite au chef de recopier les mêmes renseignements avant de les contrôler.

Le tableau relie chaque choix aux difficultés relevées en L5 et aux besoins de la direction. Les règles RG27 à RG40 précisent les conséquences de ces choix.

## 6.1 Choix organisationnels

| N° | Choix | Situation actuelle | Justification | Faiblesses / besoins |
|---|---|---|---|---|
| O-1 | Chaque semaine, le vendeur saisit ensemble rapports et frais. Le chef conserve le contrôle (RG27). | Deux copies par visite et recopie par le chef. | Une seule saisie pour 108 000 visites estimées par an. Le vendeur connaît les frais et garde les justificatifs. Le chef se concentre sur les anomalies. | F2, F3 · besoin 3 |
| O-2 | **Commande saisie en temps réel** par le vendeur, validée par le chef, puis transmise automatiquement au service vente. | Bon papier en 3 exemplaires, circuit vendeur → chef → service vente. | Le besoin 4 impose le temps réel ; la validation par le chef est maintenue. | F5, F7 · besoin 4 |
| O-3 | Le chef consulte les dernières visites et les achats, puis choisit les prospects de chaque vendeur (RG39). | Recherche manuelle dans 200 000 fiches. | Le chef garde la décision. Le système vérifie les affectations et imprime les listes. | F1, F4 · besoins 1, 10 |
| O-4 | **Relevés de commandes** générés deux fois par semaine par le service vente, par constructeur. | Établis à la main. | Rythme actuel conservé, production automatique. | F5 · besoin 6 |
| O-5 | **Clôture mensuelle de la paie** par le service marketing (notes de frais et commandes validées), calcul automatique, export vers la comptabilité. | Bons et notes transmis à la comptabilité qui recalcule. | Réalise le « processus automatisé entre la comptabilité et le service marketing » demandé (besoin 8) ; la comptabilité reste maîtresse du versement. | F9 · besoin 8 |
| O-6 | **Confirmation automatique** au client dès la validation de la commande. | Aucune. | Besoin 5. | F6 · besoin 5 |

**Deux rythmes de saisie.** À la signature, le vendeur ouvre une référence de visite avec numéro, date, type, client, vendeur et résultat C. Le bon peut donc être enregistré immédiatement. En fin de semaine, le vendeur reprend ce numéro pour compléter le rapport et les frais. La date de saisie indique la première inscription, celle de validation atteste le contrôle du dossier complet. Les autres visites sont saisies ensemble à cette échéance.

## 6.2 Choix de gestion

| N° | Règle de gestion retenue | Justification |
|---|---|---|
| G-1 | Note de frais **hebdomadaire** par vendeur, composée de lignes de **nature** déplacement ou restaurant, avec justificatif, rattachables à un rapport de visite (RG28) ; **plafond restaurant de 750 DH par semaine contrôlé à la saisie** (RG29). | Rend le plafond RG18 vérifiable (F8). |
| G-2 | **Cycle de vie de la commande** : saisie → validée → transmise → livrée → facturée, annulation possible avant transmission (RG30). Prix figés à la signature (H08). | Échéancier fiable, suivi de bout en bout. |
| G-3 | **Historisation** des affectations vendeur → territoire (RG31) et du **SMIG** (RG32). | Paie et statistiques justes sur le passé. |
| G-4 | **Bulletin de paie mensuel** par vendeur, montants figés à la clôture (RG33). | Document de paie non modifiable a posteriori. |
| G-5 | La facture conserve son numéro et ses montants HT, TVA et TTC (RG34). | Une modification du catalogue ne change pas une facture émise. |
| G-6 | **Confirmation de commande tracée** : date, canal, statut (RG35). | Preuve d'envoi, renvoi possible. |
| G-7 | **Rendez-vous mémorisés** ; une visite peut honorer un rendez-vous (RG36). | Agenda du vendeur, suivi des sociétés. |
| G-8 | **Régions** regroupant les territoires (RG37). | Extension à Rabat-Salé-Kénitra et Marrakech-Safi sans refonte (F13). |
| G-9 | Chaque chef consulte les fiches de ses territoires (RG38). | Éviter la diffusion de tout le fichier (F12). |
| G-10 | **Échéances après-vente** calculées à la livraison ; une visite non réalisée reste due et est signalée (RG40). | Aucune visite oubliée (F10). |

## 6.3 Choix techniques

| N° | Choix | Justification |
|---|---|---|
| T-1 | Une base commune au marketing, aux ventes et à la comptabilité. | Chaque service utilise le même bon. La base Oracle prévue à l’étape 2 accueillera ces données. |
| T-2 | Accès au carnet depuis un terminal connecté. | Le vendeur enregistre le bon chez le client. Le chef le contrôle le jour même. |
| T-3 | Éditions planifiées et consultation à la demande. | Les listes et états suivent le calendrier du tableau 6.4. Le chef peut ouvrir une fiche à tout moment. |
| T-4 | Accès selon le poste et le territoire. | Chaque utilisateur accède aux seules informations utiles à sa mission. |

## 6.4 Mode de traitement par besoin

| Besoin | Traitement | Mode | Déclencheur |
|---|---|---|---|
| 1 Listes hebdomadaires à prospecter | Proposition, présélection, édition | Conversationnel + édition | Chaque semaine (chef) |
| 2 Listes mensuelles après-vente | Calcul des échéances, édition | Différé planifié | 1er jour du mois |
| 3 Rapports et frais | Saisie groupée et contrôle | Conversationnel | Chaque semaine |
| 4 Commandes | Saisie, validation, carnet | Temps réel | Signature du bon |
| 5 Confirmation client | Envoi | Automatique | Validation de la commande |
| 6 Relevés constructeurs | Génération, envoi | Différé planifié | Lundi et jeudi |
| 7 Factures | Préparation puis émission | Automatique | Relevé puis livraison (H15) |
| 8 Bulletins de paie | Clôture, calcul, export | Différé + validation | Fin de mois |
| 9 Statistiques | État des commandes | Différé | Fin de semaine et de mois |
| 10 Consultation du fichier | Recherche multicritère | Conversationnel | À la demande |
