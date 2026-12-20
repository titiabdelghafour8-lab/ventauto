# L1 — Champ de l'étude

## 1.1 Domaine étudié

Le domaine est la **gestion commerciale de Ventauto pour la vente et l'après-vente** de véhicules
neufs sur la région de Casablanca-Settat :

| Inclus dans le domaine | Exclu du domaine (interfaces ou hors périmètre) |
|---|---|
| Préparation de la prospection (listes hebdomadaires) | Traitement des demandes d'essai et de documentation (RG15) |
| Visites, rapports de visite et mise à jour du fichier clients-prospects | Comptabilité générale, trésorerie, encaissements (acompte, solde) |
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

**Objectifs** déduits de l'énoncé et des 10 besoins exprimés. L'énoncé ne chiffre aucune cible :
chaque objectif est associé à un **indicateur de mesure** ; les valeurs cibles seront fixées avec la
direction lors des choix d'orientation (L6). Seules figurent ici les bornes qui découlent
directement de l'énoncé.

| N° | Objectif | Besoins | Indicateur de mesure |
|---|---|---|---|
| O1 | Fiabiliser et accélérer la préparation de la prospection | 1, 10 | Temps de préparation de la liste hebdomadaire par chef |
| O2 | Ne manquer aucune visite après-vente | 2 | Part des visites à 3 mois et à 3 ans planifiées, puis réalisées à échéance |
| O3 | Supprimer les ressaisies et les pertes de documents | 3, 4 | Nombre de saisies par rapport et par commande ; documents égarés |
| O4 | Réduire le délai commande → constructeur | 4, 6 | Délai entre signature et relevé ; avec deux relevés par semaine, une commande vérifiée doit figurer sur le relevé suivant, soit au plus quatre jours pour des lots le lundi et le jeudi, hors jours fériés |
| O5 | Informer le client et facturer sans erreur | 5, 7 | Délai d'envoi de la confirmation ; écarts entre facture et bon de commande |
| O6 | Calculer la paie des vendeurs sans erreur | 8 | Réclamations sur commissions ; dépassements du plafond de 750 DH remboursés |
| O7 | Piloter l'activité | 9 | Délai de mise à disposition des statistiques hebdomadaires et mensuelles |
| O8 | Préparer l'extension régionale | — | Effort nécessaire pour ouvrir Rabat-Salé-Kénitra et Marrakech-Safi (paramétrage, sans développement) |

## 1.3 Interfaces avec d'autres projets et systèmes

| Interface | Nature | Sens | Traitement retenu |
|---|---|---|---|
| Comptabilité / paie | Éléments variables de paie, remboursements de frais | Domaine → comptabilité | Export mensuel structuré après clôture (besoin 8 : « processus automatisé entre la comptabilité et le service marketing ») |
| Constructeurs | Relevés de commandes ; avis d'expédition | Bidirectionnel | Relevé généré (PDF/courriel) ; saisie des avis d'expédition au service vente |
| Clients | Confirmation de commande, facture | Domaine → client | Courriel et document PDF |
| Extension régionale | Nouvelles régions et territoires | — | Modèle multi-régions dès la conception (phase 2) |
| Accès au fichier | Fiches des clients et prospects | — | Consultation limitée aux territoires du chef |

## 1.4 Modalités de déroulement

Nous avons d’abord suivi le parcours des documents entre le vendeur, le chef de territoire, le service vente et la comptabilité. La comparaison des listes de prospection, des fiches clients et des rapports de visite nous a permis de repérer les informations répétées et les données à conserver.

Nous avons ensuite confronté ce fonctionnement aux dix besoins de la direction. Par exemple, la commande doit être saisie dès la signature, alors que les rapports de visite et les frais sont saisis chaque semaine. Ce décalage a guidé notre choix du lien entre le bon et le rapport de visite.

Enfin, nous avons vérifié que chaque opération dispose des données nécessaires et que les sept phases de la procédure VENTE couvrent le traitement du bon jusqu’à la facturation. La réalisation sur Oracle Cloud relève de la seconde étape de l’étude.
