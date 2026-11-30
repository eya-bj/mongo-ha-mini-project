#!/usr/bin/env bash
# Imports companies.json into companies_db.companies through the replica set
# (mongoimport finds the primary by itself), then counts documents on each node.
# Usage (from the repo root):  bash infra/scripts/import.sh [path/to/companies.json]
set -euo pipefail

# Git Bash on Windows rewrites arguments that look like Linux paths (/tmp/...); disable that.
export MSYS_NO_PATHCONV=1

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_FILE="${1:-$SCRIPT_DIR/../../data/companies.json}"
URI="mongodb://mongo1:27017,mongo2:27017,mongo3:27017/?replicaSet=rs0"

if [ ! -f "$DATA_FILE" ]; then
  echo "File not found: $DATA_FILE"
  echo "Put companies.json in data/ or pass its path as an argument."
  exit 1
fi

# Absolute path of the local file
DATA_FILE="$(cd "$(dirname "$DATA_FILE")" && pwd)/$(basename "$DATA_FILE")"
# docker.exe on Windows needs a Windows path (C:\...) for the LOCAL file; cygpath converts it.
DOCKER_SRC="$DATA_FILE"
if command -v cygpath >/dev/null 2>&1; then
  DOCKER_SRC="$(cygpath -w "$DATA_FILE")"
fi

echo "Copying $DOCKER_SRC into container mongo1..."
docker cp "$DOCKER_SRC" mongo1:/tmp/companies.json

echo "Importing (--drop makes this script safe to re-run)..."
docker exec mongo1 mongoimport --uri "$URI" \
  --db companies_db --collection companies \
  --file /tmp/companies.json --drop

docker exec mongo1 rm -f /tmp/companies.json

echo
echo "Documents per node (expected: 18801 on each):"
for node in mongo1 mongo2 mongo3; do
  count=$(docker exec "$node" mongosh --quiet \
    "mongodb://localhost:27017/?directConnection=true&readPreference=secondaryPreferred" \
    --eval "db.getSiblingDB('companies_db').companies.countDocuments()")
  echo "  $node: $count"
done
