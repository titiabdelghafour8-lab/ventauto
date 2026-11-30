# Spécifications — Ventauto

> Document de référence du projet. Toute exigence porte un identifiant stable
> (`EF-xx`, `ENF-xx`) référencé par les tests, les migrations et le rapport.
> Les règles de gestion (`RGxx`) et hypothèses (`Hxx`) sont maintenues dans
> [`model/regles.yaml`](../../model/regles.yaml) et [`model/hypotheses.yaml`](../../model/hypotheses.yaml) ;
> leur version lisible est générée dans [`docs/generated/`](../generated/).

## 1. Contexte

Ventauto (siège : Casablanca) distribue des véhicules pour plusieurs constructeurs étrangers :
600 MDH de CA, 4 000 véhicules/an, ~20 modèles, ~10 options par modèle, 20 territoires,
4 chefs de territoire, ~50 vendeurs (salariés ou indépendants multicartes), fichier de
~200 000 clients-prospects. La direction veut automatiser la gestion des activités de vente
et d'après-vente, sans modifier l'organisation sauf justification.

Cadre académique : étude de cas MERISE (Prof. S. Baina). Étape 1 (étude préalable, détaillée)
pour le **15/12/2026** ; Étape 2 : implémentation démontrée sur **Oracle Autonomous Database (OCI)**.

## 2. Acteurs et rôles applicatifs

| Rôle | Unité | Droits principaux |
|---|---|---|
| `VENDEUR` | Équipe de territoire | Ses listes, saisie de ses rapports/frais, saisie de ses commandes |
| `CHEF_TERRITOIRE` | Service marketing | Présélection des prospects, validation rapports/frais/commandes, consultation du fichier **de ses territoires** |
| `SERVICE_VENTE` | Service vente | Échéancier, relevés constructeurs, livraisons, factures |
| `COMPTABILITE` | Comptabilité | Paie, remboursements, export comptable |
| `DIRECTION` | Direction | Statistiques et tableaux de bord, lecture seule |
| `ADMIN` | DSI | Référentiels, paramètres (SMIG, taux, plafonds), comptes |

Externes : `CLIENT` (reçoit confirmation et facture), `CONSTRUCTEUR` (reçoit les relevés).

## 3. Exigences fonctionnelles

Traçabilité directe avec les 10 besoins de l'énoncé (§5) — colonne *Besoin*.

| ID | Besoin | Exigence | Critères d'acceptation |
|---|---|---|---|
| EF-01 | 1 | Le chef de territoire présélectionne des prospects par vendeur et par semaine ; le système édite la **liste hebdomadaire à prospecter** (doc. 1) par territoire et par vendeur. | Liste conforme au doc. 1 ; un prospect ne peut être programmé que pour un vendeur de son territoire ; suggestion triée par score de priorité explicable. |
| EF-02 | 2 | Édition automatique mensuelle des **visites après-vente** (doc. 2) : 1re visite ≤ 3 mois après livraison, 2e visite à 3 ans. | Échéances générées à la livraison ; visites non réalisées reportées et signalées ; nombre de visites prévues affiché. |
| EF-03 | 3 | **Saisie des rapports de visite** (doc. 5) avec mise à jour du fichier client et **saisie des frais** dans la même opération. | Résultat ∈ {C, E, R, N, D} ; dates 1re/dernière visite toujours exactes (calculées) ; plafond restaurant 750 DH/semaine contrôlé. |
| EF-04 | 4 | **Saisie en temps réel des commandes** (doc. 6) et tenue du carnet de commandes / échéancier de livraison. | Options limitées au modèle ; couleurs proposées pour le modèle ; prix figés à la signature ; totaux, remise, reprise, acompte et solde calculés. |
| EF-05 | 5 | **Confirmation de commande** envoyée au client. | Envoi tracé (date, canal, statut) ; document PDF joint ; renvoi possible. |
| EF-06 | 6 | **Relevés de commandes** par constructeur, deux fois par semaine. | Génération planifiée ; une commande n'apparaît que sur un relevé ; relevé figé après émission. |
| EF-07 | 7 | **Édition des factures**. | Numérotation séquentielle sans trou ; mentions HT / TVA / TTC et identifiants légaux ; facture émise à la livraison, non modifiable (avoir pour correction). |
| EF-08 | 8 | **Bulletins de paie des vendeurs** : fixe (SMIG) pour salariés + commissions ; remboursement des frais ; processus automatisé marketing ↔ comptabilité. | Paramètres datés (SMIG, taux) ; calcul reproductible et audité ; export vers la comptabilité ; aucun recalcul après clôture du mois. |
| EF-09 | 9 | **Statistiques** hebdomadaires et mensuelles des commandes par territoire, vendeur et type de véhicule (doc. 3). | Totaux conformes au doc. 3 (nombre, valeur, totaux par modèle, total général) ; filtres période. |
| EF-10 | 10 | **Consultation du fichier clients-prospects** par les chefs de territoire. | Recherche < 1 s sur 200 000 fiches ; fiche conforme au doc. 4 ; visibilité limitée à ses territoires. |
| EF-11 | — | Gestion des référentiels : territoires, chefs, vendeurs, constructeurs, modèles, options, couleurs. | Historisation des affectations et des tarifs. |
| EF-12 | — | Extension multi-régions (Rabat-Salé-Kénitra, Marrakech-Safi). | Ajout d'une région sans changement de code. |

## 4. Exigences non fonctionnelles

| ID | Catégorie | Exigence |
|---|---|---|
| ENF-01 | Architecture | Logique métier exclusivement dans des packages PL/SQL (couche API) ; l'application APEX n'accède jamais directement aux tables. Voir [ADR-0001](../adr/0001-thick-database.md). |
| ENF-02 | Cohérence | Le modèle MERISE (YAML) est la source unique ; diagrammes, dictionnaire et rapport en sont générés ; un test vérifie la conformité du schéma Oracle au MLD. Voir [ADR-0002](../adr/0002-model-as-code.md). |
| ENF-03 | Intégrité | Toute règle de gestion exprimable est garantie par la base (contrainte, clé, trigger ou API), jamais seulement par l'interface. |
| ENF-04 | Tests | Chaque règle de gestion a au moins un test automatisé ; couverture des packages PL/SQL ≥ 90 % ; tests d'intégration sur Oracle réel ; tests de bout en bout sur les parcours critiques. |
| ENF-05 | CI/CD | Chaque push : lint, validation du modèle, tests ; fusion sur `main` uniquement si la CI est verte ; déploiement versionné vers OCI. Voir [ADR-0003](../adr/0003-ci-cd.md). |
| ENF-06 | Sécurité | Moindre privilège par schéma ; contrôle d'accès par rôle et par territoire appliqué en base ; aucun secret dans le dépôt. |
| ENF-07 | Données personnelles | Conformité loi 09-08 (CNDP) : finalité, consentement prospect, durée de conservation, droit d'accès/rectification, journal des accès. |
| ENF-08 | Audit | Traçabilité qui/quand/quoi sur les données métier sensibles (commandes, factures, paie). |
| ENF-09 | Performance | Écrans de saisie < 1 s ; éditions périodiques < 30 s sur le volume nominal (§5) ; tests de charge sur volume 2 ans. |
| ENF-10 | Évolutivité | Nouveau territoire, région, constructeur, modèle ou taux = paramétrage, pas de code. |
| ENF-11 | Maintenabilité | Conventions de nommage, revue par PR, ADR pour toute décision structurante, documentation générée à jour (vérifiée en CI). |
| ENF-12 | Langue | Interface, éditions et documentation en français ; montants en DH, dates JJ/MM/AAAA. |

## 5. Volumétrie nominale (synthèse)

Détail et calculs : [livrable 2](../etape1/02-activite-structure.md).

| Objet | Volume |
|---|---|
| Clients-prospects | 200 000 |
| Visites de prospection | ≈ 100 000 / an |
| Commandes | ≈ 4 000 / an |
| Visites après-vente | ≈ 8 000 / an (régime établi) |
| Factures | ≈ 4 000 / an |
| Bulletins de paie | ≈ 600 / an |

## 6. Hors périmètre

Traitement des demandes d'essai et de documentation (énoncé §3.4), comptabilité générale,
gestion de stock physique des véhicules, financement (crédit/leasing) au-delà du mode de
paiement, processus internes des constructeurs.

## 7. Glossaire

| Terme | Définition |
|---|---|
| Client-prospect | Personne ou société du fichier général, cliente si elle a acheté au moins un véhicule. |
| Territoire | Subdivision géographique de la région confiée à une équipe de vendeurs. |
| Relevé de commandes | Récapitulatif des commandes adressé à un constructeur pour l'envoi des véhicules. |
| Échéancier | Carnet des véhicules commandés et de leurs dates de livraison prévues. |
| Indépendant multicarte | Vendeur non salarié travaillant aussi pour d'autres sociétés, rémunéré à la commission. |
