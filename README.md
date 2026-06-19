# SmartRetention CRM

SmartRetention CRM est un projet universitaire de CRM augmente.  
L'objectif est d'aider une equipe marketing ou relation client a identifier les clients a risque de churn, comprendre les causes probables, et proposer des actions de retention adaptees.

## Objectifs du Projet

- Construire un dataset client exploitable pour un prototype CRM.
- Calculer un score de churn pour chaque client.
- Classer les clients par niveau de risque : `Faible`, `Moyen`, `Eleve`.
- Analyser les commentaires clients avec une logique NLP simple.
- Generer une cause principale, une action recommandee, une priorite d'action et un resume IA.
- Preparer un echantillon final de 250 clients pour le prototype UI.

## Fichiers Principaux

### Dataset UI-ready complet

```text
Data/processed/smartretention_dataset_prototype_ui_ready.csv
```

Ce fichier contient le dataset final complet, pret a etre exploite par une interface.

### Echantillon final pour le prototype

```text
Data/final/smartretention_sample_250.csv
```

Ce fichier contient 250 clients representatifs, avec une diversite de risques, commentaires, causes et actions.

### Resume Excel de l'echantillon

```text
Data/final/sample_250_summary.xlsx
```

Ce fichier contient des distributions utiles pour verifier l'equilibre de l'echantillon.

## Structure du Projet

```text
SmartRetention_Data/
+-- Data/
|   +-- processed/
|   +-- final/
+-- docs/
+-- models/
+-- reports/
+-- scripts/
+-- README.md
```

## Scripts Principaux

```text
scripts/prepare_unified_dataset.py
scripts/prepare_model_dataset.py
scripts/train_churn_model.py
scripts/generate_churn_scores.py
scripts/analyze_comments_and_generate_actions.py
scripts/make_dataset_ui_ready.py
scripts/create_final_sample.py
```

Le script le plus recent pour le prototype UI est :

```bash
python scripts/create_final_sample.py
```

Il genere :

```text
Data/final/smartretention_sample_250.csv
Data/final/sample_250_summary.xlsx
```

## Colonnes Importantes

- `Customer_ID` : identifiant unique du client
- `client_name` : nom du client
- `churn_score` : score de churn entre 0 et 1
- `churn_score_percent` : score de churn en pourcentage
- `risk_level` : niveau de risque client
- `prediction_churn` : prediction metier du churn
- `commentaire_client` : commentaire client
- `commentaire_type` : type de commentaire
- `cause_principale` : cause principale detectee
- `action_recommandee` : action CRM proposee
- `priorite_action` : priorite de traitement
- `resume_ia` : resume interpretable pour l'interface

## Echantillon de 250 Clients

L'echantillon final est construit pour ne pas etre purement aleatoire. Il contient :

- 100 clients avec `risk_level = Eleve`
- 50 clients avec `risk_level = Moyen`
- 100 clients avec `risk_level = Faible`

Il conserve aussi une diversite de :

- types de commentaires
- causes principales
- actions recommandees
- niveaux de priorite

## Utilisation Recommandee

Pour le prototype UI, utiliser directement :

```text
Data/final/smartretention_sample_250.csv
```

Pour les analyses plus completes, utiliser :

```text
Data/processed/smartretention_dataset_prototype_ui_ready.csv
```

## Notes

- Le fichier d'entree UI-ready n'est pas modifie par le script d'echantillonnage.
- Les colonnes liees au modele sont conservees telles quelles.
- Les identifiants `Customer_ID` sont uniques dans l'echantillon final.
- Le random seed utilise pour la reproductibilite est `42`.
