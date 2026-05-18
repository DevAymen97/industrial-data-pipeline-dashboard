# Guide Power BI - Pipeline d'analyse de donnees industrielles

Ce guide explique comment construire un tableau de bord Power BI a partir des fichiers exportes par le projet.

## Fichiers a importer

Importer les fichiers suivants depuis Power BI Desktop :

- `data/exports/industrial_dashboard_dataset.csv`
- `data/exports/kpi_summary.csv`
- `data/exports/monthly_summary.csv`

Dans Power BI, choisir **Obtenir les donnees > Texte/CSV**, puis selectionner chaque fichier.

## Verification des types de donnees

Dans Power Query, verifier les types suivants :

- `date` : Date
- `year` : Nombre entier
- `month` : Nombre entier
- `production_quantity_tons` : Nombre decimal
- `energy_consumption_kwh` : Nombre decimal
- `downtime_minutes` : Nombre decimal
- `defect_rate` : Nombre decimal
- `quality_score` : Nombre decimal
- `energy_per_ton` : Nombre decimal
- `site`, `machine_id`, `product_type`, `shift`, `downtime_status`, `quality_status`, `anomaly_flag` : Texte

Cliquer sur **Fermer et appliquer** apres verification.

## KPI cards

Creer six cartes KPI :

1. Production totale : somme de `production_quantity_tons`
2. Consommation energetique moyenne : moyenne de `energy_consumption_kwh`
3. Temps d'arret total : somme de `downtime_minutes`
4. Nombre d'incidents de maintenance : nombre de lignes ou `maintenance_incident = Yes`
5. Score qualite moyen : moyenne de `quality_score`
6. Nombre d'anomalies : nombre de lignes ou `anomaly_flag = Yes`

Le fichier `kpi_summary.csv` contient deja ces indicateurs prepares si vous preferez utiliser une table KPI simple.

## Graphiques recommandes

Ajouter les visuels suivants :

- Production par site : graphique en barres avec `site` et somme de `production_quantity_tons`
- Tendance mensuelle de production : graphique en courbes avec `year`, `month` et somme de `production_quantity_tons`
- Consommation energetique par site : graphique en barres avec `site` et moyenne de `energy_consumption_kwh`
- Temps d'arret par machine : graphique en barres avec `machine_id` et somme de `downtime_minutes`
- Taux de defaut par type de produit : graphique en barres avec `product_type` et moyenne de `defect_rate`
- Incidents par niveau de severite : graphique en colonnes avec `incident_severity` et nombre d'incidents
- Score qualite par type de produit : graphique en barres avec `product_type` et moyenne de `quality_score`

## Filtres et slicers

Ajouter des segments pour permettre l'analyse interactive :

- Date
- Site
- Machine
- Type de produit
- Shift
- Downtime Status
- Quality Status
- Anomaly Flag

## Proposition de mise en page

Placer les six KPI en haut du rapport. Placer ensuite les graphiques de production et de qualite au centre, puis les graphiques de maintenance et d'anomalies en bas. Garder une mise en page simple, claire et professionnelle.

## Interpretation possible

Le tableau de bord doit permettre de repondre rapidement a ces questions :

- Quel site produit le plus ?
- Quels sites consomment le plus d'energie ?
- Quelles machines provoquent le plus de temps d'arret ?
- Quel type de produit a le meilleur score qualite ?
- Ou se concentrent les anomalies ?
- Comment la production evolue-t-elle mois par mois ?
