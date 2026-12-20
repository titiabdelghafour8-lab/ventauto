# Des documents au modèle conceptuel

## Dépendances du dossier de vente

Le bon (doc. 6) contient des informations répétées sur la fiche (doc. 4) et le rapport (doc. 5). La flèche part de la donnée qui détermine la cible. Le signe # marque ici un identifiant conceptuel. Dans le schéma relationnel de L8, il désigne une clé étrangère.

![GDF — noyau commun aux deux situations](../diagrams/gdf-vente.svg)

Le numéro du bon détermine la visite d’origine. Celle-ci identifie le client et le vendeur. Recopier ces deux identifiants sur la commande introduirait deux chemins susceptibles de se contredire. Une visite de suivi utilise un autre lien, de sens inverse, vers le bon livré.

## Dépendances composées de la solution future

![GDF — déterminants composés et propriétés portées](../diagrams/gdf-cles.svg)

**Prix.** Pour retrouver une option du catalogue, il faut son modèle et son numéro local. Pour retrouver le prix signé, le bon fournit déjà le modèle. Dans COMPORTER, le MLD conserve aussi le code modèle pour référencer la clé complète de l’option. CI01 impose l’égalité avec celui du bon. Le prix appliqué dépend du choix effectué sur ce bon et peut différer du tarif actuel.

**Programmation.** Une semaine et un client déterminent le vendeur retenu (CI04). Le lien est figé pour la liste publiée. Une nouvelle semaine donne une autre occurrence. En revanche, le vendeur qui suit habituellement le client peut changer. Ce dernier lien est une DF modifiable, sans engagement de stabilité.

**Historique.** Le chef d’un territoire peut changer. Le client d’une visite validée, le constructeur d’un relevé envoyé et la commande d’une facture émise restent fixes. Ces liens stables relèvent de la CIF. La cardinalité maximale de un ne suffit donc pas à établir la stabilité.

**Contrôles sémantiques.** Les deux teintes ont des rôles distincts. Les options et les lignes de frais ne sont pas des colonnes répétées. Le montant d’une dépense dépend de la note et du rang. Le SMIG applicable est daté. Le solde et les dates de suivi se déduisent des valeurs enregistrées. Les dictionnaires des deux MCD précisent les domaines et les propriétés facultatives.

## Passage du graphe au MCD

| Déterminant | Donnée ou groupe déterminé | Conséquence sur le modèle |
|---|---|---|
| Numéro de visite | Vendeur et client | Deux liens obligatoires du rapport vers les fiches concernées |
| Numéro de commande | Rapport initial et modèle | Un rapport conclut au plus une commande. Un modèle peut être choisi plusieurs fois. |
| Numéro de relevé | Constructeur | Le lot appartient à un seul destinataire. CI03 vérifie chaque ligne. |
| Numéro de facture | Commande livrée | Le numéro de commande est unique dans FACTURE. |
| Numéro de note | Semaine et vendeur | Le vendeur et la semaine identifient aussi la note métier. |

# Ordonnancement des événements

Chaque graphe suit un processus de L10. Les six graphes distinguent les échéances temporelles des réponses des partenaires. L’activité figure sur le chemin entre les événements. Le point relie les branches d’une même activité. Les conditions des sorties distinguent les résultats possibles. I12 relie la validation hebdomadaire de P1 à la paie de P4.

![GOE — P1 Prospection et visites](../diagrams/futur-goe-p1.svg)

![GOE — P2 Vente](../diagrams/futur-goe-p2.svg)

![GOE — P3 Après-vente](../diagrams/futur-goe-p3.svg)

![GOE — P4 Paie](../diagrams/futur-goe-p4.svg)

![GOE — P5 Consultation et statistiques](../diagrams/futur-goe-p5.svg)

![GOE — P6 Référentiels](../diagrams/futur-goe-p6.svg)
