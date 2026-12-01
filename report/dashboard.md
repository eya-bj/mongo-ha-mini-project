# Partie 4 · Tableau de bord ResilientData

**Responsable** · Emna

## Architecture

Le dashboard utilise Python et Streamlit. Il tourne sur le réseau Docker `mongo-cluster-net`. PyMongo reçoit la chaîne multi-hôtes de `rs0` dans la variable `MONGO_URI` et le nom de la base dans `DB_NAME`. Il interroge la collection `companies`.

## Indicateurs

Les requêtes d’Oumiama sont reprises dans [`dashboard/kpis.py`](../dashboard/kpis.py). L’interface affiche le total des entreprises, la répartition par secteur, l’effectif moyen par secteur, les cinq principaux employeurs, la proportion d’entreprises avec une URL de blog et les bureaux par pays et par ville. Les calculs sur l’effectif retiennent les valeurs numériques non négatives. Le filtre de la vue par ville permet de choisir un pays.

## Validation

L’import a été contrôlé sur les trois nœuds avec 18 801 documents par nœud. Les six indicateurs du dashboard ont été comparés aux résultats de `kpi-queries.js` sur le jeu de données importé. Le dashboard affiche notamment 7 355 entreprises avec une URL de blog renseignée, soit 39,12 %. L’affichage, le bouton d’actualisation et le filtre par pays ont été vérifiés dans Chrome.

Le [guide de démarrage](../dashboard/README.md) indique la commande Docker Compose et l’adresse locale du dashboard.
