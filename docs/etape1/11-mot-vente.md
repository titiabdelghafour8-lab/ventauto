# L11 — Modèle organisationnel des traitements : procédure VENTE

Le MOT répartit les trois opérations de vente entre quatre postes. Le tableau précise qui intervient, à quel moment et avec quel degré d’automatisation. L16 détaille les contrôles et les reprises.

![MOT — procédure VENTE](../diagrams/futur-mot.svg)

## 11.1 Tableau de la procédure

| Phase | Moment | Poste | Nature | Opération du MCT |
|---|---|---|---|---|
| PH1 Saisir la commande | Chez le client, à la signature | Vendeur | Conversationnel | OP21 |
| PH2 Contrôler et valider | Le jour même | Chef de territoire | Conversationnel | OP21 |
| PH3 Confirmer au client | À la validation | Système | Automatique | OP21 |
| PH4 Préparer les relevés | Lundi et jeudi, 8 h | Système | Automatique | OP24 |
| PH5 Vérifier et envoyer les relevés | Lundi et jeudi, matin | Service vente | Conversationnel | OP24 |
| PH6 Enregistrer la livraison | À la remise du véhicule | Service vente | Conversationnel | OP25 |
| PH7 Facturer, planifier l'après-vente | À la livraison | Système | Automatique | OP25 |

## 11.2 Choix d'organisation

La décision du chef ouvre deux voies. PH3 traite la confirmation, tandis que PH4 attend l’échéance du lot. PH5 ne déclenche pas à elle seule la livraison. PH6 attend la remise effective du véhicule. Les lundis et jeudis à 8 h constituent un calendrier proposé pour les deux relevés hebdomadaires.

- **Une opération conceptuelle peut être découpée en plusieurs phases** : OP24 est préparée par le
  système (PH4) puis vérifiée et envoyée par le service vente (PH5) ; un contrôle humain est conservé
  avant tout envoi au constructeur.
- **Le chef de territoire garde la validation** (PH2) : c'est son rôle actuel, l'organisation est
  conservée (L6, O-2). Une commande non conforme revient au vendeur (retour PH2 → PH1).
- **Les tâches répétitives sont automatiques** (PH3, PH4, PH7) : confirmation, regroupement par
  constructeur, numérotation des factures et calcul des échéances après-vente.
- **L'encaissement du solde** à la livraison (PH6) relève de la trésorerie, hors du domaine (L1) :
  il est mentionné comme tâche mais n'est pas géré par le système.
