# DEPLOY WITH: chmod +x <this file> && ./<this file>    # requires DATABRICKS_HOST/TOKEN env vars
#
# Chapter 39, Listing 39.3 - Power BI SP auth setup:
#
# Extracted from the chapter generator script.

# Power BI SP auth setup:
#
# 1. Create an Entra app registration: sp-retail-powerbi-prod
#    (Entra > App registrations > New). Note the Application (client) ID.
#
# 2. Create a client secret under "Certificates & secrets"; store in Azure
#    Key Vault (Chapter 27 pattern).
#
# 3. Grant the SP permissions inside Databricks:
databricks GRANT USAGE ON CATALOG main_prod TO `sp-retail-powerbi-prod`;
databricks GRANT USAGE ON SCHEMA main_prod.retail TO `sp-retail-powerbi-prod`;
databricks GRANT SELECT ON ALL TABLES IN SCHEMA main_prod.retail
    TO `sp-retail-powerbi-prod`;
databricks GRANT CAN_USE ON WAREHOUSE retail_exec_bi
    TO `sp-retail-powerbi-prod`;
#
# 4. In Power BI Service: Settings > Datasets > (your dataset) > Data
#    source credentials > OAuth2. Enter the client ID and secret; save.
#
# 5. Power BI Service now uses the SP for every refresh and every
#    DirectQuery call against the dataset.
