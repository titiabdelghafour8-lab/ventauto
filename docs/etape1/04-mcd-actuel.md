# L4 — Modèle conceptuel des données de la situation actuelle

Source unique : [`model/actuel/mcd.yaml`](../../model/actuel/mcd.yaml). Le diagramme, le
[dictionnaire des données](../generated/actuel/mcd.md), les [règles de gestion](../generated/regles.md)
et les [hypothèses](../generated/hypotheses.md) en sont générés ; leur cohérence est vérifiée
automatiquement (identifiants, unicité des propriétés, cardinalités, références aux règles).

Pour rester lisible, le MCD est présenté en **deux vues** par domaine. Une entité d'une autre
vue, utile pour comprendre une association, apparaît en pointillés gris (entité de contexte). Le
**MCD complet**, figure d'ensemble, est en [annexe](annexe-mcd-complets.md).

![MCD — organisation commerciale et prospection](../diagrams/actuel-mcd-organisation-prospection.svg)

![MCD — commandes, catalogue et constructeurs](../diagrams/actuel-mcd-commande-catalogue.svg)

**Notation** : entités en rectangles (identifiant souligné), associations en ellipses,
cardinalités `min,max` près de l'entité concernée, `(R)` pour l'identification relative, triangle
`XT` pour une spécialisation avec partition. Les contraintes inter-associations (inclusion, CIF)
sont présentées dans le tableau du §4.4 plutôt que sur le schéma, dont elles brouillaient la
lecture.

## 4.1 Démarche

1. **Recensement des données** sur les documents 1 à 6 et dans le texte de l'énoncé
   (dictionnaire brut, §4.2).
2. **Épuration** : suppression des synonymes et polysèmes, mise à l'écart des **données
   calculées** (non mémorisées) et des **paramètres de mise en page**.
3. **Dépendances fonctionnelles** entre propriétés élémentaires ; regroupement en entités
   autour de leurs identifiants.
4. **Associations et cardinalités** justifiées par une règle de gestion (RG) ou, à défaut,
   par une hypothèse complémentaire (H).
5. **Contraintes d'intégrité** non exprimables par les cardinalités.
6. **Validation automatique** du modèle (outil `merise`, intégration continue).

## 4.2 Dictionnaire brut et épuration

| Donnée sur le document | Doc. | Traitement | Propriété retenue |
|---|---|---|---|
| Représentant nom / N° | 1, 2, 4, 5 | conservée | `nom_vendeur`, `num_vendeur` |
| Territoire | 1, 2, 4 | conservée | `code_territoire`, `nom_territoire` |
| Nom chef de territoire, téléphone | 1 | conservée | `nom_chef`, `tel_chef` |
| Période du … au … | 1, 2, 3 | paramètre d'édition (sauf semaine de prospection) | `date_lundi` (SEMAINE) |
| Nom client, N° client, adresse | 1, 2, 4, 5, 6 | conservée | `nom_client`, `num_client`, `adresse_client` |
| M. / Mme / Mlle | 6 | conservée | `civilite` |
| Profession | 4, 6 | conservée | `profession` |
| Tél. client | 6 | conservée | `tel_client` |
| Date première / dernière visite | 4 | **calculée** (H04) | — |
| Véhicules achetés (modèle, date) | 4 | **calculée** (H04, H05) | — |
| Véhicule (modèle / date) de l'après-vente | 2 | **calculée** depuis la commande livrée | — |
| Nombre de visites prévues | 2 | **calculée** | — |
| Commandes nombre / valeur, totaux | 3 | **calculées** | — |
| N° rapport, date | 5 | conservée | `num_rapport`, `date_visite` |
| Résultat C / E / R / N / D | 5 | conservée | `resultat_visite` |
| Note de frais montant, justificatif O/N | 5 | conservée (H12) | `montant_frais`, `justificatif_frais` |
| N° bon, date | 6 | conservée | `num_commande`, `date_commande` |
| Modèle (code, libellé), année | 6 | conservée | `code_modele`, `lib_modele`, `annee_vehicule` |
| Couleur extérieure / intérieure | 6 | conservée (H09) | `code_couleur`, `lib_couleur`, `type_couleur` |
| Prix du véhicule TTC | 6 | conservée, prix **appliqué** (H08) ≠ prix catalogue | `prix_vehicule_ttc` |
| Options (code, libellé, prix) | 6 | conservée | `num_option`, `lib_option`, `prix_option_applique` |
| Total, montant de remise, total à payer, solde | 6 | **calculées** (H07) | — |
| Taux de remise, reprise, acompte | 6 | conservées | `taux_remise`, `montant_reprise`, `lib_reprise`, `montant_acompte` |
| Date de livraison prévue | 6 | conservée (échéancier) | `date_livraison_prevue` |
| Mode de paiement | 6 | conservée | `mode_paiement` |
| Signature | 6 | hors système d'information (support physique) | — |

Propriétés ajoutées car nécessaires aux traitements décrits dans le texte : type de visite
(prospection / après-vente), type de client (particulier / société), statut du vendeur
(spécialisation), taux de commission, date de livraison effective, relevé de commandes,
facture, constructeur.

## 4.3 Justification des cardinalités

| Association | Cardinalités | Justification |
|---|---|---|
| RESPONSABLE | CHEF_TERRITOIRE 1,n — TERRITOIRE 1,1 | Un territoire a un seul chef ; un chef en a 5 (RG02). |
| AFFECTER | VENDEUR 1,1 — TERRITOIRE 1,n | Un vendeur appartient à une équipe (H01) ; chaque territoire a une équipe (RG04). |
| RATTACHER | CLIENT_PROSPECT 1,1 — TERRITOIRE 0,n | Rattachement géographique unique (H02). |
| SUIVRE | CLIENT_PROSPECT 0,1 — VENDEUR 0,n | Un représentant sur la fiche, absent pour un prospect jamais visité (H03). |
| PROGRAMMER (ternaire) | VENDEUR 0,n — CLIENT_PROSPECT 0,n — SEMAINE 1,n | Une ligne de liste = (vendeur, client, semaine) (RG09). Une semaine n'existe que si elle est programmée. |
| ETABLIR | VENDEUR 0,n — RAPPORT_VISITE 1,1 | Un rapport a un seul auteur (H11). |
| CONCERNER | RAPPORT_VISITE 1,1 — CLIENT_PROSPECT 0,n | Un rapport porte sur un client (H11). |
| CONCLURE | RAPPORT_VISITE 0,1 — COMMANDE 1,1 | Toute commande naît d'une visite de résultat « C », de prospection ou d'après-vente (H06, H23) ; une visite au plus une commande. Le client et le vendeur de la commande se déduisent du rapport : pas d'association redondante. |
| PORTER_SUR | COMMANDE 1,1 — MODELE 0,n | Un bon porte sur un véhicule d'un modèle (RG25). |
| TEINTE_EXTERIEURE / TEINTE_INTERIEURE | COMMANDE 1,1 — COULEUR 0,n | Une couleur extérieure et une intérieure par bon (RG25). |
| COMPORTER | COMMANDE 0,n — OPTION 0,n, porte `prix_option_applique` | Options choisies au prix de la signature (RG23, H08). La propriété dépend du couple (commande, option). |
| PROPOSER_OPTION | MODELE 0,n — OPTION 1,1 (R) | Une option est propre à un modèle et identifiée relativement à lui (RG13). |
| PROPOSER_COULEUR | MODELE 1,n — COULEUR 1,n | Gamme de couleurs par modèle (H09). |
| FABRIQUER | MODELE 1,1 — CONSTRUCTEUR 1,n | Un modèle a un constructeur (RG26, H16). |
| FIGURER | COMMANDE 0,1 — RELEVE_COMMANDES 1,n | Une commande figure sur un relevé une fois transmise (H14). |
| ADRESSER | RELEVE_COMMANDES 1,1 — CONSTRUCTEUR 0,n | Un relevé par constructeur destinataire (H14). |
| FACTURER | FACTURE 1,1 — COMMANDE 0,1 | Une facture par commande livrée (H15). |
| SUIVI_APRES_VENTE | RAPPORT_VISITE 0,1 — COMMANDE 0,n | Une visite après-vente porte sur un véhicule vendu ; au plus deux par commande (H13, CI07). |

**Spécialisation** : VENDEUR → VENDEUR_SALARIE / VENDEUR_INDEPENDANT avec **partition (XT)** :
tout vendeur est soit salarié, soit indépendant, jamais les deux (RG05). Les sous-types portent
les propriétés propres (CNSS et date d'embauche ; ICE et date de contrat) et justifient des
règles de paie différentes (RG06, RG07).

## 4.4 Contraintes d'intégrité

Le détail est généré dans le [dictionnaire](../generated/actuel/mcd.md#contraintes-dintégrité).
Les plus structurantes :

- **CI01 (inclusion)** — les options d'une commande appartiennent au modèle commandé.
- **CI02 (inclusion)** — les couleurs de la commande sont proposées pour ce modèle et du bon type.
- **CI03 (inclusion)** — un relevé ne contient que des commandes de modèles du constructeur destinataire.
- **CI04 (CIF)** — sur la ternaire PROGRAMMER, (client, semaine) → vendeur : une semaine donnée,
  un client ne figure que sur la liste d'un seul vendeur.
- **CI05** — un rapport qui conclut une commande a pour résultat C ; une visite après-vente porte
  sur une commande et peut elle-même conclure une nouvelle commande (réachat, H23).
- **CI07** — au plus deux visites après-vente par commande, par le vendeur de la vente, après livraison.

## 4.5 Données calculées

Total, montant de remise, total à payer, solde, dates de première et dernière visite,
véhicules achetés, échéances après-vente et chiffre d'affaires par vendeur sont **calculés**
(règles de calcul dans le dictionnaire). Ne pas les mémoriser évite toute incohérence entre
un bon de commande et ses totaux.

## 4.6 Hypothèses complémentaires

L'énoncé laisse des points ouverts ; 23 hypothèses justifiées sont retenues et tracées dans la [liste des hypothèses](../generated/hypotheses.md) (en annexe du rapport). Les plus déterminantes pour le MCD : H01
(vendeur sur un territoire), H06 (commande issue d'une visite), H08 (prix figés), H09 (couleurs
codifiées), H12 (frais portés par le rapport), H18 (200 jours ouvrés), H23 (réachat lors d'une
visite après-vente).

## 4.7 Limites du modèle actuel

Ce MCD décrit fidèlement l'organisation papier ; il en reprend donc les limites, à lever dans le
MCD actualisé (L8) :

- **pas d'historique** : affectation vendeur → territoire, rattachement client → territoire et
  tarifs (prix catalogue) ne gardent que la valeur courante ;
- **frais non qualifiés** : la nature des frais (déplacement, restaurant) n'est pas mémorisée,
  le plafond de 750 DH/semaine est invérifiable (H12) ;
- **rendez-vous non mémorisés** (H17) ; **paie** hors domaine (pas de bulletin ni de paramètres
  SMIG / taux datés) ;
- **une seule région** implicite.

## 4.8 Chiffres du modèle

15 entités (dont 2 sous-types), 19 associations (dont 1 ternaire et 1 porteuse de propriété),
1 spécialisation, 9 contraintes d'intégrité, 11 données calculées. L'énoncé fournit 26 règles de gestion
(16 portant sur les données, toutes rattachées au MCD ; 6 sur les traitements, reprises au MCT ;
4 d'organisation).
