<!-- Généré par merise à partir de model/ — ne pas modifier à la main. -->

# MOT — procédure VENTE

Procédure organisant le processus **P2** du MCT.

| Phase | Moment | Poste | Nature | Opération(s) du MCT |
|----------------------------------------|------------------------------|--------------------------------|---------------|----------------------------------------|
| **PH1** Saisir la commande | Chez le client, à la signature | Vendeur (sur le terrain) | conversationnel | OP21 Traiter la commande ferme |
| **PH2** Contrôler et valider la commande | Le jour même | Chef de territoire | conversationnel | OP21 Traiter la commande ferme |
| **PH3** Confirmer au client | À la validation | Système (traitement automatique) | automatique | OP21 Traiter la commande ferme |
| **PH4** Préparer les relevés | Lundi et jeudi, 8 h | Système (traitement automatique) | automatique | OP24 Établir les relevés de commandes |
| **PH5** Vérifier et envoyer les relevés | Lundi et jeudi, matin | Service vente | conversationnel | OP24 Établir les relevés de commandes |
| **PH6** Enregistrer la livraison | À la remise du véhicule | Service vente | conversationnel | OP25 Enregistrer la livraison et facturer |
| **PH7** Facturer et planifier l'après-vente | À la livraison | Système (traitement automatique) | automatique | OP25 Enregistrer la livraison et facturer |

## Description des phases

### PH1 — Saisir la commande

- **Poste** : Vendeur (sur le terrain) · **Nature** : conversationnel · **Moment** : Chez le client, à la signature
- **Entrées** : Bon de commande signé par le client
- **Sorties** : Commande saisie
  1. Ouvrir ou retrouver le rapport minimal de résultat C et y rattacher le bon
  2. Choisir modèle, couleurs et options parmi ceux proposés pour le modèle
  3. Saisir remise ou reprise, acompte, mode de paiement, date de livraison prévue
  4. Vérifier les totaux calculés, faire signer, remettre le récapitulatif au client

### PH2 — Contrôler et valider la commande

- **Poste** : Chef de territoire · **Nature** : conversationnel · **Moment** : Le jour même
- **Entrées** : Commande saisie
- **Sorties** : Commande validée ; Commande à corriger
- **Suite** : PH3 si validation
- **Suite** : PH4 si validation et échéance du lot
- **Suite** : PH1 si commande à corriger
  1. Vérifier la cohérence avec le rapport de visite et le client
  2. Contrôler remise et reprise
  3. Valider, ou renvoyer au vendeur avec un motif

### PH3 — Confirmer au client

- **Poste** : Système (traitement automatique) · **Nature** : automatique · **Moment** : À la validation
- **Entrées** : Commande validée
- **Sorties** : Confirmation envoyée ou échec signalé
  1. Produire le récapitulatif PDF
  2. Envoyer courriel ou SMS
  3. Tracer l'envoi et signaler les échecs

### PH4 — Préparer les relevés

- **Poste** : Système (traitement automatique) · **Nature** : automatique · **Moment** : Lundi et jeudi, 8 h
- **Entrées** : Commandes validées non transmises
- **Sorties** : Relevés prêts
  1. Regrouper les commandes par constructeur
  2. Produire un relevé par constructeur
  3. Préparer les bases de facturation

### PH5 — Vérifier et envoyer les relevés

- **Poste** : Service vente · **Nature** : conversationnel · **Moment** : Lundi et jeudi, matin
- **Entrées** : Relevés prêts
- **Sorties** : Relevés envoyés ; Échéancier à jour
- **Suite** : PH6 si remise effective
  1. Vérifier chaque relevé
  2. Envoyer au constructeur
  3. Les commandes passent à l'état transmise

### PH6 — Enregistrer la livraison

- **Poste** : Service vente · **Nature** : conversationnel · **Moment** : À la remise du véhicule
- **Entrées** : Véhicule livré au client
- **Sorties** : Commande livrée
  1. Saisir la date de livraison effective
  2. Encaisser le solde (trésorerie, hors domaine)

### PH7 — Facturer et planifier l'après-vente

- **Poste** : Système (traitement automatique) · **Nature** : automatique · **Moment** : À la livraison
- **Entrées** : Commande livrée
- **Sorties** : Facture émise ; Échéances après-vente
  1. Émettre la facture numérotée (HT, TVA, TTC)
  2. Calculer les échéances à 3 mois et 3 ans
