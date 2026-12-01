# ResilientData · Dashboard d’Emna

Le dashboard Python/Streamlit présente les six indicateurs de [`queries/kpi-queries.js`](../queries/kpi-queries.js). L’application lit `MONGO_URI` et `DB_NAME` dans son environnement. Elle utilise la collection `companies` en lecture seule.

## Premier lancement sous Windows

1. Ouvre **Docker Desktop** et attends que le moteur soit démarré. Place le fichier fourni dans `data/companies.json` à la racine du projet.
   Si tu avais déjà démarré le conteneur individuel `mongo-local`, arrête-le avec `docker stop mongo-local` pour libérer le port `27017`.
2. Depuis la racine du projet, démarre le cluster MongoDB 7.0.

   ```powershell
   cd infra
   docker compose up -d
   docker compose logs mongo-init
   ```

   Attends que les journaux affichent un nœud `PRIMARY` et deux nœuds `SECONDARY`.
3. Dans le même terminal PowerShell, remonte à la racine et exécute le script d’import avec Git Bash. L’import remplace la collection `companies` et doit afficher **18 801** documents sur chacun des trois nœuds.

   ```powershell
   cd ..
   & "$env:ProgramFiles\Git\bin\bash.exe" infra/scripts/import.sh
   ```

   Dans Git Bash, la commande depuis la racine est `bash infra/scripts/import.sh`.
4. Depuis la racine du projet, démarre le dashboard avec les deux fichiers Compose. Le deuxième fichier ajoute le service Streamlit au réseau du cluster.

   ```powershell
   docker compose -f infra/docker-compose.yml -f dashboard/compose.dashboard.yml up -d --build dashboard
   ```

5. Ouvre **[http://localhost:8501](http://localhost:8501)** dans Chrome.

## Relancer avec les données déjà importées

Relance la commande de l’étape 4. Les volumes Docker conservent les données entre deux démarrages.

Dans le dashboard, **Actualiser les données** relit les indicateurs dans MongoDB. Dans **Implantations**, clique sur **Par ville** pour afficher la répartition par ville et filtrer par pays. Les graphiques de répartition donnent accès aux tableaux complets.

## Paramètres pour intégrer le service

| Paramètre | Valeur |
| --- | --- |
| Service Compose | `dashboard` |
| Framework | Python 3.12 et Streamlit |
| Port | `8501` |
| Réseau | `mongo-cluster-net` |
| `MONGO_URI` | `mongodb://mongo1:27017,mongo2:27017,mongo3:27017/?replicaSet=rs0` |
| `DB_NAME` | `companies_db` |

Le bloc à intégrer sous `services:` figure dans [`compose.dashboard.yml`](compose.dashboard.yml).
