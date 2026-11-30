# L8 — MCD actualisé et modèle logique des données

## 8.1 MCD actualisé

Source : [`model/futur/mcd.yaml`](../../model/futur/mcd.yaml) ;
[dictionnaire des données](../generated/futur/mcd.md) généré. Le MCD actuel (L4) est repris et ses
limites (§4.7) sont levées selon les choix d'orientation (L6) :

| Évolution | Objets ajoutés ou modifiés | Règles |
|---|---|---|
| Extension régionale | REGION, association APPARTENIR | RG37 |
| Historique des affectations | AFFECTATION (dates de début et de fin) remplace l'association AFFECTER | RG31 |
| Frais qualifiés et plafond contrôlable | NOTE_FRAIS (hebdomadaire), LIGNE_FRAIS (nature, montant, justificatif), identifiée relativement à la note | RG28, RG29 |
| Rendez-vous | RENDEZ_VOUS, associations PRENDRE_RDV, RDV_AVEC, HONORER | RG36 |
| Cycle de vie de la commande | `statut_commande`, `date_validation_commande` | RG30 |
| Confirmation au client | CONFIRMATION | RG35 |
| Facture légale | montants HT, TVA, TTC figés sur FACTURE | RG34 |
| Paie | BULLETIN_PAIE (montants figés), SMIG daté, APPLIQUER_SMIG, REMBOURSER | RG32, RG33 |
| Protection des données | `consentement_prospection`, `date_consentement`, `email_client` | RG38 |
| Traçabilité de la saisie | dates de saisie et de validation des rapports | RG27 |

Le MCD actualisé compte 23 entités (dont 2 sous-types) et 32 associations. Il est présenté en trois
vues par domaine (entités de contexte en pointillés gris) ; le MCD complet, figure d'ensemble, est
en [annexe](annexe-mcd-complets.md) et les contraintes d'intégrité dans le
[dictionnaire](../generated/futur/mcd.md#contraintes-dintégrité).

![MCD futur — organisation commerciale et clients](../diagrams/futur-mcd-organisation.svg)

![MCD futur — visites, frais et paie](../diagrams/futur-mcd-activite.svg)

![MCD futur — commandes, catalogue et facturation](../diagrams/futur-mcd-vente.svg)


**Choix de modélisation à justifier en soutenance** :

- les montants de FACTURE et de BULLETIN_PAIE sont **mémorisés** bien qu'ils soient calculables :
  ce sont des documents émis qui ne doivent plus changer, même si les commandes, le taux de TVA ou
  le taux de commission évoluent (RG33, RG34, H26) ;
- le **fixe** du bulletin n'est pas mémorisé : il se déduit du SMIG appliqué, lui-même historisé ;
- l'auteur des validations n'est pas modélisé : il est tracé par le journal d'audit (H24).

## 8.2 Modèle logique des données (MLD)

Le MLD est **dérivé automatiquement** du MCD par l'outil du projet, qui applique les règles de passage :

| Règle | Énoncé | Exemple |
|---|---|---|
| R1 | Toute entité devient une table ; son identifiant devient la clé primaire. | CLIENT_PROSPECT (**num_client**, …) |
| R2 | Un sous-type devient une table dont la clé est celle du sur-type (clé étrangère). | VENDEUR_SALARIE (**#num_vendeur**, …) |
| R3 | Une entité identifiée relativement reçoit la clé de l'entité forte dans sa clé primaire. | OPTION (**#code_modele**, **num_option**, …) |
| R4 | Une association binaire avec une cardinalité `x,1` devient une clé étrangère du côté `x,1` ; obligatoire pour `1,1`, facultative pour `0,1`, unique si l'autre côté est aussi `x,1`. | COMMANDE (…, #num_rapport unique, #code_modele) |
| R5 | Toute autre association devient une table dont la clé réunit les clés des entités reliées — réduite aux entités déterminantes en cas de CIF. | PROGRAMMER (**#num_client**, **#date_lundi**, #num_vendeur, score_priorite) |

Lorsqu'une table référence deux fois la même table, chaque clé étrangère porte le nom de son
association : COMMANDE (…, #code_couleur_teinte_exterieure, #code_couleur_teinte_interieure).

Le schéma relationnel complet (26 tables) et la description de chaque table sont générés dans le
[MLD](../generated/futur/mld.md), reproduit en annexe du rapport.
