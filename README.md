# Industrial Data Pipeline & Analytics Dashboard

**Titre CV en francais :** Pipeline d'analyse de donnees industrielles - Python, PostgreSQL, Power BI

## Objectif du projet

Ce projet simule un pipeline data industriel inspire des environnements de production, mining et manufacturing. Il genere des donnees industrielles, les nettoie avec Python/Pandas, controle leur qualite, les charge dans PostgreSQL, execute des analyses SQL, puis exporte des fichiers prets pour Power BI et Streamlit.

Le projet est concu pour un etudiant de premiere annee en **Ingenierie Informatique, Big Data et Cloud Computing**. Il est plus complet qu'une simple analyse CSV, mais reste realiste et explicable pendant un entretien de stage.

## Pourquoi ce projet est utile

Il montre des competences importantes pour un stage data :

- simulation et comprehension de donnees metier
- nettoyage et transformation avec Pandas
- controles de qualite des donnees
- modelisation simple dans PostgreSQL
- analyse SQL
- preparation de donnees pour Power BI
- creation d'un dashboard Streamlit simple
- organisation professionnelle d'un projet GitHub

## Technologies utilisees

- Python
- Pandas
- NumPy
- PostgreSQL
- SQLAlchemy
- SQL
- Matplotlib
- Streamlit
- Power BI-ready CSV export
- Git/GitHub

## Structure du projet

```text
industrial-data-pipeline-dashboard/
|-- config/
|   |-- config.py
|-- data/
|   |-- raw/
|   |-- processed/
|   |-- exports/
|   |-- reports/
|-- notebooks/
|   |-- exploratory_analysis.ipynb
|-- sql/
|   |-- schema.sql
|   |-- analysis_queries.sql
|-- src/
|   |-- generate_data.py
|   |-- clean_data.py
|   |-- data_quality.py
|   |-- load_to_postgres.py
|   |-- run_sql_analysis.py
|   |-- export_for_powerbi.py
|-- dashboard/
|   |-- streamlit_app.py
|   |-- powerbi_dashboard_guide.md
|-- logs/
|   |-- pipeline.log
|-- requirements.txt
|-- README.md
|-- .env.example
|-- .gitignore
```

## Etapes du pipeline data

1. **Generation des donnees** : creation d'un fichier CSV brut avec 1500 lignes principales et des problemes volontaires.
2. **Nettoyage** : suppression des doublons, standardisation des textes, traitement des valeurs manquantes et correction des valeurs negatives.
3. **Transformation** : ajout de colonnes calculees comme `energy_per_ton`, `downtime_status`, `quality_status` et `anomaly_flag`.
4. **Controle qualite** : verification des colonnes obligatoires, valeurs positives, dates valides, doublons et plages de valeurs.
5. **Chargement PostgreSQL** : insertion dans les tables `sites`, `machines`, `products` et `production_records`.
6. **Analyse SQL** : execution de requetes pour analyser la production, l'energie, les incidents, la qualite et les anomalies.
7. **Export Power BI** : creation de fichiers CSV propres pour construire un tableau de bord.
8. **Dashboard Streamlit** : visualisation simple et interactive des indicateurs principaux.

## Base de donnees PostgreSQL

Le schema contient quatre tables simples :

- `sites` : liste des sites industriels
- `machines` : machines associees aux sites
- `products` : types de produits
- `production_records` : donnees de production nettoyees et enrichies

Ce schema reste volontairement simple pour etre compris et explique facilement.

## Controles de qualite des donnees

Le script `src/data_quality.py` verifie notamment :

- absence de valeurs manquantes dans `site`
- production positive
- score qualite entre 0 et 100
- taux de defaut entre 0 et 15
- dates valides
- consommation energetique positive
- temps d'arret non negatif
- colonnes obligatoires presentes
- absence de doublons sur `record_id`

Le rapport est sauvegarde dans `data/reports/data_quality_report.txt`.

## Analyses SQL

Le fichier `sql/analysis_queries.sql` contient 12 requetes, par exemple :

- production totale par site
- tendance mensuelle de production
- consommation energetique moyenne par site
- energie moyenne par tonne par type de produit
- machines avec le plus de temps d'arret
- incidents par severite
- score qualite moyen par type de produit
- anomalies par site

Les resultats sont exportes dans `data/exports/sql_results/`.

## Tableau de bord Power BI

Les fichiers suivants sont prepares pour Power BI :

- `data/exports/industrial_dashboard_dataset.csv`
- `data/exports/kpi_summary.csv`
- `data/exports/monthly_summary.csv`

Le guide detaille se trouve dans `dashboard/powerbi_dashboard_guide.md`.

## Dashboard Streamlit

Le dashboard Streamlit affiche :

- KPI de production, energie, downtime, incidents, qualite et anomalies
- filtres par site, machine, produit, shift, annee et mois
- graphiques de production, downtime, qualite et anomalies

## Installation

Creer un environnement virtuel :

```bash
python -m venv venv
```

Activer l'environnement :

```bash
venv\Scripts\activate
```

Installer les dependances :

```bash
pip install -r requirements.txt
```

## Configuration PostgreSQL

Copier le fichier `.env.example` vers `.env`, puis modifier les valeurs :

```text
DB_HOST=localhost
DB_PORT=5432
DB_NAME=industrial_data
DB_USER=postgres
DB_PASSWORD=your_password
```

Creer une base PostgreSQL nommee `industrial_data` avant de lancer le chargement.

## Execution du pipeline

Lancer les scripts dans cet ordre :

```bash
python src/generate_data.py
python src/clean_data.py
python src/data_quality.py
python src/load_to_postgres.py
python src/run_sql_analysis.py
python src/export_for_powerbi.py
```

Le chargement PostgreSQL et l'analyse SQL necessitent une base PostgreSQL configuree.

## Lancer Streamlit

```bash
streamlit run dashboard/streamlit_app.py
```

## Screenshots

Ajouter ici des captures d'ecran :

- dashboard Power BI
- dashboard Streamlit
- rapport de qualite des donnees
- resultats SQL

## Ce que l'etudiant apprend

- structurer un projet data proprement
- simuler des donnees industrielles realistes
- nettoyer des donnees avec Pandas
- creer des indicateurs metier simples
- appliquer des controles qualite
- charger des donnees dans PostgreSQL
- ecrire des requetes SQL d'analyse
- preparer des donnees pour Power BI
- presenter un projet technique sur GitHub

## Description CV

**Industrial Data Pipeline & Analytics Dashboard - Python, PostgreSQL, Power BI**  
Developpement d'un pipeline d'analyse de donnees industrielles : nettoyage et transformation avec Python/Pandas, controle de qualite des donnees, stockage dans PostgreSQL, analyse avec SQL et creation d'un tableau de bord Power BI pour suivre la production, la consommation energetique, les arrets machines et la qualite.

Version simple :

**Pipeline d'analyse de donnees industrielles - Python, PostgreSQL, Power BI**  
Creation d'un pipeline data pour le traitement de donnees industrielles simulees : nettoyage avec Python/Pandas, controle qualite des donnees, stockage PostgreSQL, analyse SQL et visualisation des indicateurs cles avec Power BI.

## Ameliorations futures possibles

- ajouter plus de donnees historiques
- ajouter des tests unitaires simples
- ajouter une table calendrier pour Power BI
- automatiser le pipeline avec un script `main.py`
- ajouter des captures d'ecran dans le README
- enrichir le dashboard Power BI avec plus d'indicateurs de performance
