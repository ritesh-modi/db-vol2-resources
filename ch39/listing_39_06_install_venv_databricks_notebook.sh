# DEPLOY WITH: chmod +x <this file> && ./<this file>    # requires DATABRICKS_HOST/TOKEN env vars
#
# Chapter 39, Listing 39.6 - Install (in a venv or a Databricks notebook).
#
# Extracted from the chapter generator script.

# Install (in a venv or a Databricks notebook).
pip install dbt-databricks

# profiles.yml (typically at ~/.dbt/profiles.yml)
retail:
  target: dev
  outputs:
    dev:
      type: databricks
      host:  adb-1234567890.azuredatabricks.net
      http_path: /sql/1.0/warehouses/abc123def456
      catalog: main_dev
      schema:  retail_dbt
      auth_type: oauth
      client_id:     "{{ env_var('DATABRICKS_CLIENT_ID') }}"
      client_secret: "{{ env_var('DATABRICKS_CLIENT_SECRET') }}"
      threads: 8                    # concurrent model runs

# dbt_project.yml (repo root)
name: 'retail'
version: '1.0.0'
profile: 'retail'
models:
  retail:
    +materialized: view             # default; override per folder
    staging:
      +materialized: view
    intermediate:
      +materialized: table
    marts:
      +materialized: table

# Run it.
dbt deps      # install packages
dbt run       # build the whole DAG in dependency order
dbt test      # run the data tests
