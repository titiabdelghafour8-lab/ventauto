# L6 — Choix d'orientation

Les choix répondent aux faiblesses du [bilan](05-bilan.md) (F1 à F13) et aux 10 besoins de
l'énoncé. Conformément au souhait de la direction, **la structure de l'entreprise est conservée**
(territoires, chefs de territoire, service marketing, service vente, comptabilité) ; seules les
**modifications de procédures** listées en 6.1 sont proposées, chacune justifiée. Les nouvelles
règles de gestion qui en découlent (RG27 à RG40) complètent la [liste des règles](../generated/regles.md).

## 6.1 Choix organisationnels

| N° | Choix | Situation actuelle | Justification | Faiblesses / besoins |
|---|---|---|---|---|
| O-1 | **Saisie à la source par le vendeur** des rapports de visite et des frais (dans la même opération), au plus tard le jour ouvré suivant la visite ; le chef de territoire **valide** au lieu de ressaisir (RG27). | Le vendeur rédige en 2 exemplaires, le chef recopie dans le fichier. | Supprime ≈ 108 000 recopies par an et libère le chef (≈ 135 rapports/jour) pour l'animation commerciale ; le contrôle hiérarchique est conservé. **Seule modification de répartition des tâches proposée.** Variante si elle est refusée : saisie hebdomadaire par le chef (besoin 3 au sens strict), techniquement identique. | F2, F3 · besoin 3 |
| O-2 | **Commande saisie en temps réel** par le vendeur, validée par le chef, puis transmise automatiquement au service vente. | Bon papier en 3 exemplaires, circuit vendeur → chef → service vente. | Le besoin 4 impose le temps réel ; la validation par le chef est maintenue. | F5, F7 · besoin 4 |
| O-3 | **Présélection assistée** : le système propose au chef, par vendeur, les prospects du territoire classés par un score explicable ; le chef retient la liste (RG39). | Sélection manuelle dans 200 000 fiches. | Le chef garde la décision (besoin 1) ; le score rend visible l'historique (récence, résultat des visites, achats, type de client). | F1, F4 · besoins 1, 10 |
| O-4 | **Relevés de commandes** générés deux fois par semaine par le service vente, par constructeur. | Établis à la main. | Rythme actuel conservé, production automatique. | F5 · besoin 6 |
| O-5 | **Clôture mensuelle de la paie** par le service marketing (notes de frais et commandes validées), calcul automatique, export vers la comptabilité. | Bons et notes transmis à la comptabilité qui recalcule. | Réalise le « processus automatisé entre la comptabilité et le service marketing » demandé (besoin 8) ; la comptabilité reste maîtresse du versement. | F9 · besoin 8 |
| O-6 | **Confirmation automatique** au client dès la validation de la commande. | Aucune. | Besoin 5. | F6 · besoin 5 |

## 6.2 Choix de gestion

| N° | Règle de gestion retenue | Justification |
|---|---|---|
| G-1 | Note de frais **hebdomadaire** par vendeur, composée de lignes de **nature** déplacement ou restaurant, avec justificatif, rattachables à un rapport de visite (RG28) ; **plafond restaurant de 750 DH par semaine contrôlé à la saisie** (RG29). | Rend le plafond RG18 vérifiable (F8). |
| G-2 | **Cycle de vie de la commande** : saisie → validée → transmise → livrée → facturée, annulation possible avant transmission (RG30). Prix figés à la signature (H08). | Échéancier fiable, suivi de bout en bout. |
| G-3 | **Historisation** des affectations vendeur → territoire (RG31) et du **SMIG** (RG32). | Paie et statistiques justes sur le passé. |
| G-4 | **Bulletin de paie mensuel** par vendeur, montants figés à la clôture (RG33). | Document de paie non modifiable a posteriori. |
| G-5 | **Facture** à numérotation séquentielle sans trou, montants HT, TVA et TTC figés (RG34). | Obligations de facturation ; une correction passe par un avoir (Étape 2). |
| G-6 | **Confirmation de commande tracée** : date, canal, statut (RG35). | Preuve d'envoi, renvoi possible. |
| G-7 | **Rendez-vous mémorisés** ; une visite peut honorer un rendez-vous (RG36). | Agenda du vendeur, suivi des sociétés. |
| G-8 | **Régions** regroupant les territoires (RG37). | Extension à Rabat-Salé-Kénitra et Marrakech-Safi sans refonte (F13). |
| G-9 | **Consentement** du prospect et durée de conservation sans contact (RG38). | Conformité loi 09-08 (F12). |
| G-10 | **Échéances après-vente** calculées à la livraison ; une visite non réalisée reste due et est signalée (RG40). | Aucune visite oubliée (F10). |

## 6.3 Choix techniques

| N° | Choix | Justification |
|---|---|---|
| T-1 | **Oracle Autonomous Database** sur Oracle Cloud Infrastructure ; application **Oracle APEX**. | Imposé par l'énoncé (Étape 2) ; base gérée (sauvegardes, correctifs, haute disponibilité) sans administrateur dédié. |
| T-2 | Architecture **« thick database »** : règles de gestion en PL/SQL, l'interface n'accède pas aux tables ([ADR-0001](../adr/0001-thick-database.md)). | Règles appliquées quel que soit le canal, testables. |
| T-3 | **Interface web adaptative** (ordinateur au siège, smartphone ou tablette pour les vendeurs). | Saisie à la source (O-1, O-2) sans matériel spécifique. |
| T-4 | **Traitements en ligne** pour la saisie et la consultation ; **traitements différés planifiés** pour les éditions périodiques (tableau 6.4). | Chaque besoin traité au bon rythme. |
| T-5 | **Sécurité** : authentification, rôles (vendeur, chef, service vente, comptabilité, direction, administrateur), visibilité limitée à ses territoires appliquée en base, journal d'audit. | Données personnelles et financières (F12). |
| T-6 | **Interfaces** : courriel et PDF pour clients et constructeurs ; export structuré mensuel vers la comptabilité. | Pas d'intégration lourde avec les systèmes des partenaires. |

## 6.4 Mode de traitement par besoin

| Besoin | Traitement | Mode | Déclencheur |
|---|---|---|---|
| 1 Listes hebdomadaires à prospecter | Proposition, présélection, édition | Conversationnel + édition | Chaque semaine (chef) |
| 2 Listes mensuelles après-vente | Calcul des échéances, édition | Différé planifié | 1er jour du mois |
| 3 Rapports de visite et frais | Saisie, validation | Conversationnel | Chaque visite / validation quotidienne |
| 4 Commandes | Saisie, validation, carnet | Temps réel | Signature du bon |
| 5 Confirmation client | Envoi | Automatique | Validation de la commande |
| 6 Relevés constructeurs | Génération, envoi | Différé planifié | Lundi et jeudi |
| 7 Factures | Génération | Automatique | Livraison |
| 8 Bulletins de paie | Clôture, calcul, export | Différé + validation | Fin de mois |
| 9 Statistiques | Tableaux de bord | Conversationnel | À la demande |
| 10 Consultation du fichier | Recherche multicritère | Conversationnel | À la demande |
