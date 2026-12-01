# **Company Data Analysis and Dashboard KPIs**



## Overview



This module provides 19 MongoDB analytical queries and 6 dashboard KPIs based on the companies dataset.



All queries have been individually tested, and both scripts have been successfully executed on MongoDB 7.0.



## Files



\- `queries.js`: 19 analytical and data quality queries.

\- `kpi-queries.js`: 6 dashboard KPIs, including geographical distribution by country and city.

\- `README.md`: execution instructions and dashboard integration guide.



## Database configuration



\- Database: `companies\_db`

\- Collection: `companies`

\- Replica set: `rs0`

\- Docker network: `mongo-cluster-net`



Connection URI from inside the Docker network:



`mongodb://mongo1:27017,mongo2:27017,mongo3:27017/?replicaSet=rs0`



The dashboard should use the `MONGO\_URI` and `DB\_NAME` environment variables, as defined in the main repository README.



## Run the queries



Start the replica set and import the dataset by following `infra/README.md`.



From the repository root, using Windows CMD:



```cmd

docker exec -i mongo1 mongosh --quiet --file /dev/stdin < queries\\queries.js

```



To execute all dashboard KPIs:



```cmd

docker exec -i mongo1 mongosh --quiet --file /dev/stdin < queries\\kpi-queries.js

```

## Dashboard integration



The following KPIs are implemented in `kpi-queries.js`.



| KPI | Description | Output fields | Suggested visualization |

|---|---|---|---|

| 1 | Total companies | total\_companies | Counter card |

| 2 | Companies by category | category, count | Bar or pie chart |

| 3 | Average employees by category | category, average\_employees | Bar chart |

| 4 | Top 5 companies by workforce | name, number\_of\_employees | Horizontal bar chart |

| 5 | Digital presence | total\_companies, with\_blog, without\_blog, blog\_ratio, blog\_percentage | Doughnut chart |

| 6a | Office distribution by country | country, office\_count | Map or bar chart |

| 6b | Office distribution by city | city, country, office\_count | Bar chart or map |

## 

## Integration instructions



The dashboard should:



1\. Connect to the MongoDB replica set using the configured environment variables.

2\. Reuse the filters and aggregation pipelines from `kpi-queries.js` with the selected MongoDB driver.

3\. Return query results through the application backend.

4\. Display the six KPIs using dynamic visualizations.



The scripts are written for mongosh. Shell-specific instructions such as `print()` and `printjson()` should be replaced with application-level result handling.



KPI values must be calculated dynamically from MongoDB and must not be hardcoded.

## 

## Data quality and interpretation



\- KPI 2: Missing and null categories are labelled Unknown.

\- KPI 3: Missing, negative and non-numeric employee counts are excluded.

\- KPI 4: Only valid non-negative employee counts are considered.

\- KPI 5: Digital presence is based on a non-empty blog URL. Blog availability is not verified.

\- KPI 6: Geographical distribution counts registered offices, not unique companies, headquarters or employees. Missing geographical information is excluded.



## Validation



\- 19 analytical queries: individually tested.

\- 6 dashboard KPIs: individually tested.

\- Both scripts: successfully executed with exit code 0.



Local validation was performed on a standalone MongoDB 7.0 instance. Integration with the replica set and dashboard remains to be validated.



All queries are read-only and do not modify the original dataset.

