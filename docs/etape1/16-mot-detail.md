# L16 — Description exhaustive du MOT de la procédure VENTE

## 16.1 De la signature à la confirmation

Nous suivons ici un bon depuis la signature du client jusqu’à la remise du véhicule. Le [tableau en annexe](../generated/futur/mot.md) reprend les entrées et les sorties des sept phases. Les cas de refus, d’échec d’envoi et de report de livraison précisent à quel moment le dossier peut reprendre son cours.

**PH1 · Vendeur, chez le client · Saisie interactive (OP21).** À la signature, le vendeur ouvre ou retrouve le rapport minimal de résultat C et y rattache le bon. Il contrôle le modèle, l’année, les deux teintes et les options. Il enregistre les prix convenus, la remise, la reprise éventuelle, l’acompte, le mode de paiement et la livraison prévue. Il vérifie que l’acompte ne dépasse pas le montant à payer et remet le récapitulatif au client. La commande passe à l’état SAISIE.

**PH2 · Chef de territoire, le jour même · Contrôle interactif (OP21).** Le chef rapproche le bon du rapport, vérifie le client et examine la remise et la reprise. En cas d’écart, il communique le motif au vendeur. Le bon reste en saisie et revient en PH1. Après accord, le chef date la validation et fait passer la commande à VALIDEE.

**PH3 · Système, dès validation · Envoi automatique (OP21).** Le système produit le PDF récapitulatif et transmet la confirmation par courriel ou SMS. Chaque tentative conserve la date, le canal et son issue. En cas d’ECHEC, le système signale l’incident. Après vérification des coordonnées, une nouvelle tentative conserve la trace de la première. Seul un envoi réussi porte le statut ENVOYEE.

## 16.2 Du relevé à la remise des clés

**PH4 · Système, lundi et jeudi à 8 h · Préparation automatique (OP24).** Le système sélectionne les bons validés en attente de transmission et les répartit selon le constructeur du modèle. Il prépare un relevé par destinataire et les bases de facturation, sans attribuer de numéro de facture (H15). La préparation laisse les commandes à l’état VALIDEE.

**PH5 · Service vente, dans la matinée · Vérification interactive (OP24).** Avant l’envoi, le service vérifie le destinataire, le contenu et le maintien de chaque bon à l’état VALIDEE. Une annulation reste possible jusque-là. Le service écarte les bons annulés, envoie le relevé puis rattache les bons transmis au relevé et actualise l’échéancier. En cas d’envoi incertain, il vérifie la réception avant toute réexpédition. Une commande TRANSMISE sort des sélections suivantes.

**PH6 · Service vente, à la remise · Saisie interactive (OP25).** Le service retrouve le bon transmis et enregistre la date réelle de livraison. La trésorerie traite le solde hors du système étudié. Si la remise est reportée, la date effective reste vide. La remise enregistrée fait passer le bon à LIVREE.

**PH7 · Système, à la livraison · Facturation automatique (OP25).** Le système vérifie l’absence de facture pour le bon, attribue un numéro séquentiel et contrôle que le montant HT augmenté de la TVA correspond au TTC. Il émet la facture et passe le bon à FACTUREE. Une reprise doit réutiliser la facture existante. Les visites à trois mois et à trois ans se calculent à partir de la date effective.

## 16.3 Exemple de vente

Prenons un véhicule de 200 000 DH TTC avec 10 000 DH d’options. Une remise de 5 % sur l’ensemble représente 10 500 DH. Le montant à payer est donc de 199 500 DH. Après un acompte de 20 000 DH, le solde est de **179 500 DH**.

Si le chef valide ce bon le mardi, le service vente l’inclut dans le relevé du jeudi. Le lundi suivant, le bon a déjà été transmis et ne doit plus figurer dans la sélection. Supposons que la livraison prévue le 10 janvier 2027 soit reportée au 15 janvier. Selon les hypothèses H15 et H21, la facture est émise le 15 janvier. La première visite doit avoir lieu au plus tard le **15 avril 2027** et la seconde est prévue le **15 janvier 2030**.
