"""
Chapter 46, Listing 46.9 - Every caller loads by alias. No version numbers in application code.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER A: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Every caller loads by alias. No version numbers in application code.
import mlflow

UC_NAME = "main_prod.retail.recommender_model"

# Python caller (notebook, batch job, Databricks App).
model = mlflow.pyfunc.load_model(f"models:/{UC_NAME}@prod")
preds = model.predict(X)

# Model Serving endpoint config (Chapter 43 Section 43.3) also points
# at the alias, not a version number. Same indirection everywhere:
#
#   served_entities:
#     - entity_name:  main_prod.retail.recommender_model
#       entity_alias: prod
#
# Result: promotion is `set_registered_model_alias(..., 'prod', new_version)`
# and every caller picks up the new model on its next call.
