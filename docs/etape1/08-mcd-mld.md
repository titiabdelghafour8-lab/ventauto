# L8 — MCD actualisé et modèle logique des données

## 8.1 MCD actualisé

Le tableau relie les limites du modèle actuel (§4.7) aux changements retenus en L6.

| Évolution | Objets ajoutés ou modifiés | Règles |
|---|---|---|
| Extension régionale | REGION, association APPARTENIR | RG37 |
| Historique des affectations | AFFECTATION (dates de début et de fin) remplace l'association AFFECTER | RG31 |
| Frais qualifiés et plafond contrôlable | NOTE_FRAIS (hebdomadaire), LIGNE_FRAIS (nature, montant, justificatif), identifiée relativement à la note | RG28, RG29 |
| Rendez-vous | RENDEZ_VOUS, associations PRENDRE_RDV, RDV_AVEC, HONORER | RG36 |
| Cycle de vie de la commande | `statut_commande`, `date_validation_commande` | RG30 |
| Confirmation au client | CONFIRMATION | RG35 |
| Facturation | montants HT, TVA, TTC figés sur FACTURE | RG34 |
| Paie | BULLETIN_PAIE (montants figés), SMIG daté, APPLIQUER_SMIG, REMBOURSER | RG32, RG33 |
| Consultation du fichier | CLIENT_PROSPECT, RATTACHER et RESPONSABLE | RG38 |
| Traçabilité de la saisie | dates de saisie et de validation des rapports | RG27 |

Le MCD actualisé compte 23 entités (dont 2 sous-types) et 32 associations. Il est présenté en trois
vues par domaine (entités de contexte en pointillés gris) ; le MCD complet, figure d'ensemble, est
en [annexe](annexe-mcd-complets.md) et les contraintes d'intégrité dans le
[dictionnaire](../generated/futur/mcd.md#contraintes-dintégrité).

**Triangle XT.** L’exclusion (X) interdit le cumul des statuts. La totalité (T) impose un statut à chaque vendeur. Le salarié reçoit le SMIG et une commission. L’indépendant reçoit seulement la commission. Les deux ont droit au remboursement des frais.

![MCD futur — organisation commerciale et clients (XT : salarié ou indépendant)](../diagrams/futur-mcd-organisation.svg)

![MCD futur — visites, frais et paie](../diagrams/futur-mcd-activite.svg)

![MCD futur — commandes, catalogue et facturation](../diagrams/futur-mcd-vente.svg)


**Montants et dates conservés**

- les montants de FACTURE et de BULLETIN_PAIE sont **mémorisés** bien qu'ils soient calculables :
  ce sont des documents émis qui ne doivent plus changer, même si les commandes, le taux de TVA ou
  le taux de commission évoluent (RG33, RG34, H26) ;
- le **fixe** du bulletin n'est pas mémorisé : il se déduit du SMIG appliqué, lui-même historisé ;
- la date de validation distingue une note contrôlée d’une note en attente (H24).

## 8.2 Modèle logique des données (MLD)

Pour passer du modèle conceptuel au modèle relationnel, nous avons examiné les identifiants et les cardinalités de chaque association. Par exemple, un bon de commande se rattache à un seul rapport de visite. La table COMMANDE reçoit donc la clé étrangère num_rapport. Une contrainte d’unicité empêche de rattacher deux bons au même rapport.

| Règle | Énoncé | Exemple |
|---|---|---|
| R1 | Toute entité devient une table ; son identifiant devient la clé primaire. | CLIENT_PROSPECT (**num_client**, …) |
| R2 | Un sous-type devient une table dont la clé est celle du sur-type (clé étrangère). | VENDEUR_SALARIE (**#num_vendeur**, …) |
| R3 | Une entité identifiée relativement reçoit la clé de l'entité forte dans sa clé primaire. | OPTION (**#code_modele**, **num_option**, …) |
| R4 | Une association binaire avec une cardinalité `x,1` devient une clé étrangère du côté `x,1` ; obligatoire pour `1,1`, facultative pour `0,1`, unique si l'autre côté est aussi `x,1`. | COMMANDE (…, #num_rapport unique, #code_modele) |
| R5 | Toute autre association devient une table dont la clé réunit les clés des entités reliées — réduite aux entités déterminantes en cas de CIF. | PROGRAMMER (**#num_client**, **#date_lundi**, #num_vendeur) |

Lorsqu'une table référence deux fois la même table, chaque clé étrangère porte le nom de son
association : COMMANDE (…, #code_couleur_teinte_exterieure, #code_couleur_teinte_interieure).

En appliquant ces cinq règles, nous obtenons **26 tables**. L’annexe [MLD](../generated/futur/mld.md) donne pour chacune la liste des colonnes, leur type et les clés primaires et étrangères.
