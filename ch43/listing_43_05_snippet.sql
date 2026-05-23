-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 43, Listing 43.5 - extracted listing
--
 

# Grant query permission to the retail app's service principal.
# Never hand out CAN_MANAGE to application SPs; they should not be able
# to redeploy the model they depend on.

GRANT CAN_QUERY
ON SERVING ENDPOINT `retail-recommender`
TO `retail-app-sp@contoso.onmicrosoft.com`;

-- The MLOps team SP keeps CAN_MANAGE for promotions and rollbacks.
GRANT CAN_MANAGE
ON SERVING ENDPOINT `retail-recommender`
TO `mlops-prod-sp@contoso.onmicrosoft.com`;

-- The on-call group reads metrics for alerting.
GRANT CAN_VIEW_METRICS
ON SERVING ENDPOINT `retail-recommender`
TO `oncall-ml@contoso.onmicrosoft.com`;
