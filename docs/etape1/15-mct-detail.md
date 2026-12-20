# L15 — Description complète du MCT

## 15.1 Prospection et visites (P1)

Les douze opérations se répartissent entre six processus. Dans les exemples qui suivent, E désigne un événement déclencheur, I un événement intermédiaire et R un résultat. Les règles d’émission figurent dans le [MCT en annexe](../generated/futur/mct.md).

**OP11 et OP12.** En début de semaine (E01), le chef consulte les fiches de son territoire et répartit les visites. La présélection enregistrée produit les listes R11. Une demande de rendez-vous (E02) donne lieu à la vérification des deux interlocuteurs puis à la réservation datée R12. Un rendez-vous ne prouve pas qu’une visite a eu lieu.

**OP13.** La clôture hebdomadaire (E04) regroupe les visites effectuées (E03). Le vendeur complète les rapports ouverts à la signature et saisit les autres avec leurs dépenses. Avec 690 DH de restaurant déjà déclarés, 60 DH atteignent le plafond et 61 DH déclenchent une correction (R14). Le contrôle distingue les rapports conformes (R13) du contrôle des frais (I12), y compris une semaine sans dépense.

## 15.2 Vente (P2)

**OP21.** Le bon signé (E21) fixe les conditions de la vente. Le contrôle porte sur la visite C, le client, les options et le solde. Une anomalie entraîne une demande de correction (R21). Un bon conforme actualise le carnet (I22). La confirmation aboutie produit R22. Une tentative infructueuse est enregistrée et peut être reprise sans recréer le bon.

**OP24.** Les bons validés (I22) attendent l’une des deux échéances hebdomadaires (E22). Seuls les bons non annulés et non transmis sont en attente. Chaque constructeur reçoit son relevé (R23). Le traitement prépare aussi les bases de facturation. Aucun relevé vide n’est produit.

**OP25.** La commande transmise (I23) et la remise réelle du même véhicule (E23) déclenchent la saisie de la date effective, la facture R24 et le calcul des deux échéances. Une date prévisionnelle dépassée ne suffit donc pas pour facturer.

## 15.3 Après-vente et paie (P3 et P4)

**OP31 et OP32.** Au début du mois (E31), OP31 sélectionne les visites à venir dans le mois et les échéances antérieures sans visite réalisée. Chaque vendeur reçoit sa liste R31. Pour le mois écoulé, OP32 rapproche les échéances des rapports après-vente de chaque commande et produit l’état R32. Une visite manquante explique ainsi à la fois un écart passé et une relance à venir.

**OP41.** La fin du mois (E41) et la validation de toutes les notes du mois (I12) autorisent ensemble la clôture. Une note en correction la suspend. Selon l’hypothèse H10, le taux individuel s’applique au chiffre d’affaires TTC des commandes fermes du mois. Le montant versé additionne la commission, les frais validés et, pour les seuls salariés, le SMIG applicable. La clôture fige les montants et produit les bulletins et l’export comptable (R41).

## 15.4 Consultation et référentiels (P5 et P6)

**OP51 et OP52.** Une demande autorisée (E51) restitue la fiche du territoire concerné (R51). Hors du périmètre du chef, aucune donnée n’est retournée (R53). À la fin de chaque semaine et de chaque mois (E52), l’état R52 regroupe nombres et valeurs par territoire, vendeur et modèle. L’affectation à la date de vente évite de déplacer les ventes historiques lors d’une mutation.

**OP61.** Lorsque les territoires, les équipes ou le catalogue évoluent (E61), la mise à jour des référentiels (R61) permet de préparer les prochaines listes et commandes. Une nouvelle affectation conserve la période précédente pour les statistiques.
