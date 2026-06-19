# Dictionnaire de données — SmartRetention CRM

## 1. Présentation générale du dataset

Le dataset utilisé dans le projet SmartRetention CRM est un dataset e-commerce unifié contenant les données comportementales, transactionnelles et relationnelles de 6000 clients.

Le dataset a  été enrichi par :

- une colonne `client_name` contenant des noms fictifs pour faciliter la démonstration du prototype ;
- une colonne `commentaire_client` contenant des commentaires synthétiques générés pour une partie des clients ;

Les commentaires ne sont pas présents pour tous les clients afin de simuler une situation réaliste : dans une plateforme e-commerce, tous les clients ne laissent pas forcément un avis ou un feedback.

---

## 2. Dictionnaire des colonnes

| Colonne | Type | Description | Rôle CRM | Utilisation dans le projet |
|---|---|---|---|---|
| `Customer_ID` | Texte | Identifiant unique du client. | Permet d’identifier chaque client de manière unique. | Clé principale du dataset. |
| `client_name` | Texte | Nom fictif attribué au client pour la démonstration. | Facilite l’affichage dans le prototype CRM. | Utilisé dans les écrans du prototype. |
| `account_age_months` | Numérique | Ancienneté du compte client en mois. | Permet d’évaluer la maturité de la relation client. | Variable d’entrée du modèle churn. |
| `avg_order_value` | Numérique | Montant moyen d’une commande effectuée par le client. | Mesure la valeur moyenne d’achat du client. | Variable d’entrée du modèle churn et indicateur de valeur client. |
| `total_orders` | Numérique | Nombre total de commandes réalisées par le client. | Mesure la fréquence d’achat et l’activité commerciale. | Variable d’entrée du modèle churn. |
| `days_since_last_purchase` | Numérique | Nombre de jours écoulés depuis le dernier achat. | Permet de détecter l’inactivité récente du client. | Variable importante pour prédire le churn. |
| `discount_usage_rate` | Numérique | Taux d’utilisation des réductions ou promotions. | Indique la dépendance du client aux promotions. | Variable d’entrée du modèle et indicateur de sensibilité commerciale. |
| `return_rate` | Numérique | Taux de retour des produits commandés. | Permet d’identifier des problèmes potentiels liés aux produits ou à l’expérience d’achat. | Variable d’entrée du modèle churn. |
| `customer_support_tickets` | Numérique | Nombre de tickets ou demandes adressés au support client. | Mesure les problèmes ou incidents rencontrés par le client. | Variable d’entrée du modèle churn et indicateur de satisfaction. |
| `loyalty_member` | Catégoriel | Indique si le client fait partie du programme de fidélité. | Permet d’évaluer le niveau d’attachement du client à la marque. | Variable d’entrée du modèle après encodage. |
| `browsing_frequency_per_week` | Numérique | Fréquence de navigation hebdomadaire sur la plateforme. | Mesure l’activité digitale du client. | Variable d’entrée du modèle churn. |
| `cart_abandonment_rate` | Numérique | Taux d’abandon panier. | Permet de détecter les freins dans le parcours d’achat. | Variable d’entrée du modèle et signal d’insatisfaction potentielle. |
| `product_review_score_avg` | Numérique | Note moyenne donnée aux produits par le client. | Mesure la satisfaction liée aux produits. | Variable d’entrée du modèle churn. |
| `engagement_score` | Numérique | Score global d’engagement du client. | Évalue l’implication du client envers la plateforme. | Variable importante pour prédire le churn. |
| `satisfaction_score` | Numérique | Score de satisfaction globale du client. | Mesure la qualité perçue de l’expérience client. | Variable importante pour prédire le churn et générer des commentaires. |
| `price_sensitivity_index` | Numérique | Indice de sensibilité du client au prix. | Permet d’identifier les clients sensibles aux variations de prix. | Variable d’entrée du modèle et utilisée pour générer des commentaires liés au prix. |
| `churned` | Catégoriel | Indique si le client a churné historiquement : `Yes` ou `No`. | Représente l’attrition client observée. | Variable cible du modèle de prédiction du churn. |
| `commentaire_client` | Texte | Commentaire synthétique généré pour certains clients. | Simule la voix du client et permet d’introduire une dimension qualitative. | Utilisé pour préparer la future brique NLP du prototype. |
| `commentaire_type` | Catégoriel | Type du commentaire : `Positif`, `Neutre`, `Négatif` ou vide. | Donne une indication générale sur le sentiment du client. | Utilisé pour l’analyse des feedbacks clients et les futurs écrans de sentiment. |

---

## 3. Remarque sur la colonne `churned`

La colonne `churned` représente la vérité historique utilisée pour entraîner le modèle de prédiction.

Elle ne doit pas être interprétée comme un score calculé par le CRM. Elle indique simplement si, dans les données historiques, le client a effectivement quitté la plateforme ou non.

Dans le prototype utilisateur, cette colonne ne sera pas forcément affichée. Elle sera remplacée par des informations plus exploitables pour l’utilisateur métier, comme :

- le score de risque de churn ;
- le niveau de risque : faible, moyen ou élevé ;
- les facteurs explicatifs ;
- les actions recommandées.

---

## 4. Remarque sur les commentaires clients

Le dataset initial ne contenait pas de commentaires textuels réels. Pour simuler la voix du client dans le cadre du MVP, une colonne `commentaire_client` a été ajoutée.

Ces commentaires sont synthétiques et générés de manière cohérente avec les variables existantes du client, par exemple :

- faible satisfaction et tickets support élevés → commentaire négatif sur le support ;
- taux d’abandon panier élevé → commentaire sur les frais ou le passage au paiement ;
- forte sensibilité au prix → commentaire sur les prix ou les promotions ;
- satisfaction élevée et bon engagement → commentaire positif.

Cette extension permet de préparer l’intégration d’une brique NLP dans le CRM augmenté.