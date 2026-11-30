# L1 — Champ de l'étude

## 1.1 Domaine étudié

Le domaine est la **gestion commerciale de Ventauto pour la vente et l'après-vente** de véhicules
neufs sur la région de Casablanca-Settat :

| Inclus dans le domaine | Exclu du domaine (interfaces ou hors périmètre) |
|---|---|
| Préparation de la prospection (listes hebdomadaires) | Traitement des demandes d'essai et de documentation (RG15) |
| Visites, rapports de visite et mise à jour du fichier clients-prospects | Comptabilité générale, trésorerie, encaissements |
| Prise de commande (bon de commande) et carnet de commandes | Financement (dossiers de crédit et de leasing) |
| Relevés de commandes aux constructeurs, échéancier, livraisons | Logistique physique et stock des véhicules |
| Facturation des véhicules | Processus internes des constructeurs |
| Notes de frais et éléments variables de paie des vendeurs | Gestion RH (recrutement, contrats, congés) |
| Visites et suivi après-vente | Atelier, entretien, garantie |
| Statistiques commerciales et consultation du fichier | Marketing de masse (campagnes, publicité) |

**Acteurs externes** (consigne de l'énoncé) : le **client-prospect** et le **constructeur**.
**Unités internes** : vendeurs (équipes de territoire), chefs de territoire (service marketing),
service vente, comptabilité, direction.

## 1.2 Politique et objectifs de l'entreprise

**Politique déclarée** : la direction décide d'**automatiser la gestion des activités de vente et
d'après-vente** (acquisition d'un ordinateur et réalisation du logiciel), **sans modifier a priori
l'organisation** — toute modification proposée devra être justifiée.

**Objectifs** déduits de l'énoncé et des 10 besoins exprimés, formulés de manière mesurable
(les valeurs cibles sont des propositions à valider avec la direction) :

| N° | Objectif | Besoins | Indicateur proposé |
|---|---|---|---|
| O1 | Fiabiliser et accélérer la préparation de la prospection | 1, 10 | Liste hebdomadaire produite en moins de 10 min par chef et par semaine |
| O2 | Ne manquer aucune visite après-vente | 2 | 100 % des visites à 3 mois et 3 ans planifiées ; taux de réalisation suivi |
| O3 | Supprimer les ressaisies et les pertes de documents | 3, 4 | Saisie unique de chaque rapport et commande ; zéro double papier archivé |
| O4 | Réduire le délai commande → constructeur | 4, 6 | Toute commande vérifiée figure sur le relevé suivant (≤ 3,5 jours) |
| O5 | Informer le client et facturer sans erreur | 5, 7 | Confirmation envoyée le jour de la commande ; factures sans écart avec le bon |
| O6 | Calculer la paie des vendeurs sans erreur | 8 | Zéro réclamation sur commissions ; plafond de frais appliqué automatiquement |
| O7 | Piloter l'activité | 9 | Statistiques hebdomadaires et mensuelles disponibles sans retraitement manuel |
| O8 | Préparer l'extension régionale | — | Ajout de Rabat-Salé-Kénitra et Marrakech-Safi par paramétrage |

## 1.3 Interfaces avec d'autres projets et systèmes

| Interface | Nature | Sens | Traitement retenu |
|---|---|---|---|
| Comptabilité / paie | Éléments variables de paie, remboursements de frais | Domaine → comptabilité | Export mensuel structuré après clôture (besoin 8 : « processus automatisé entre la comptabilité et le service marketing ») |
| Constructeurs | Relevés de commandes ; avis d'expédition | Bidirectionnel | Relevé généré (PDF/courriel) ; saisie des avis d'expédition au service vente |
| Clients | Confirmation de commande, facture | Domaine → client | Courriel et document PDF |
| Extension régionale | Nouvelles régions et territoires | — | Modèle multi-régions dès la conception (phase 2) |
| Protection des données | Fichier de 200 000 personnes | — | Conformité loi 09-08 (déclaration CNDP, consentement, conservation) |

## 1.4 Modalités de déroulement

**Démarche** : MERISE — étude préalable (recueil, conception globale, étude détaillée) puis
réalisation sur Oracle Autonomous Database. La découpe en phases, les jalons et la
*Definition of Done* de chaque phase sont décrits dans la [feuille de route](../PHASES.md).

**Équipe** : quatre membres, chacun responsable d'un axe (données, traitements, application,
rapport/qualité) et relecteur d'un autre axe.

**Jalons** : P1 recueil (05/12/2026) · P2 conception globale (10/12/2026) ·
P3 étude détaillée et **remise de l'Étape 1 (15/12/2026)** · Étape 2 jusqu'à la soutenance.

**Méthode de travail** :
- le modèle MERISE est décrit en fichiers texte versionnés ([ADR-0002](../adr/0002-model-as-code.md)) ;
  diagrammes et dictionnaires en sont générés et contrôlés automatiquement ;
- toute modification passe par une revue (Pull Request) et une intégration continue verte ;
- les hypothèses prises là où l'énoncé est muet sont tracées ([hypothèses](../generated/hypotheses.md))
  et à valider auprès du commanditaire.

**Sources d'information** : énoncé et documents annexes 1 à 6 (états et documents actuels).
