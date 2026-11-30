# MongoDB High Availability and Company Analytics (Mini-project ADM 2026-2027)

3-node MongoDB replica set (rs0) with Docker Compose, analytical queries on companies.json, and a KPI dashboard.

## Structure
- `infra/`      Docker Compose, replica set init, import (Eya)
- `queries/`    19 MongoDB queries (B)
- `dashboard/`  KPI web app (C)
- `report/`     Technical report, one file per part
- `data/`       companies.json (NOT committed, given by the professor)

## Conventions
- Database: `companies_db`, collection: `companies`, replica set: `rs0`
- Network: `mongo-cluster-net`, nodes: `mongo1`, `mongo2`, `mongo3`
- Connection string: `mongodb://mongo1:27017,mongo2:27017,mongo3:27017/?replicaSet=rs0`
- The dashboard reads `MONGO_URI` and `DB_NAME` from environment variables.

## How to run
(to be completed once the cluster is ready)
