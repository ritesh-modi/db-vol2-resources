# DEPLOY WITH: chmod +x <this file> && ./<this file>    # requires DATABRICKS_HOST/TOKEN env vars
#
# Chapter 39, Listing 39.2 - Steps to publish a workbook with SP auth:
#
# Extracted from the chapter generator script.

# Steps to publish a workbook with SP auth:
#
# 1. Create a service principal (Chapter 27 Section 27.3):
#       sp-retail-tableau-prod
#    with the OAuth M2M client secret stored in Azure Key Vault.
#
# 2. Grant the SP the minimum permissions in Databricks:
databricks GRANT USAGE ON CATALOG main_prod TO `sp-retail-tableau-prod`;
databricks GRANT USAGE ON SCHEMA main_prod.retail TO `sp-retail-tableau-prod`;
databricks GRANT SELECT ON main_prod.retail.mv_revenue_by_region_month
    TO `sp-retail-tableau-prod`;
# Also grant USE on the warehouse so the SP can run queries there.
databricks GRANT CAN_USE ON WAREHOUSE retail_exec_bi
    TO `sp-retail-tableau-prod`;
#
# 3. In Tableau Server / Cloud: when publishing the workbook,
#    choose "Embedded credentials" and pick "OAuth" with the
#    SP-account option. Paste the client ID and the client
#    secret (fetched from Key Vault at publish time).
#
# 4. Tableau Server / Cloud caches the refreshed token and
#    uses it on every scheduled refresh.
#
# 5. Rotate the SP client secret every 90 days; each rotation
#    requires re-publishing the workbook with the new secret.
#    Plan the rotation day deliberately.
