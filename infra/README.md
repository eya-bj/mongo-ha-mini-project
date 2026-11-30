# Infrastructure: MongoDB replica set rs0 (3 nodes)

Run all commands from the `infra/` folder (Docker Desktop must be running).

## Start the cluster
```
docker compose up -d
docker compose logs mongo-init        # should end with the 3 members and their states
```
`mongo-init` runs `rs.initiate()` once and exits (status "Exited (0)" is normal).

## Import the data
Put `companies.json` in `data/` at the repo root, then from the repo root:
```
bash infra/scripts/import.sh
```
It prints the document count on each node (18801 expected everywhere).

## Connect
- From another container on `mongo-cluster-net` (e.g. the dashboard):
  `mongodb://mongo1:27017,mongo2:27017,mongo3:27017/?replicaSet=rs0`
- From your machine (host ports 27017, 27018, 27019), a single node:
  `mongodb://localhost:27017/?directConnection=true`
  (`mongo1`, `mongo2`, `mongo3` only resolve inside the Docker network.)
- Shell: `docker exec -it mongo1 mongosh`

## Stop / reset
```
docker compose stop        # stop, keep data
docker compose down        # remove containers, keep data (volumes)
docker compose down -v     # remove everything, including data
```
