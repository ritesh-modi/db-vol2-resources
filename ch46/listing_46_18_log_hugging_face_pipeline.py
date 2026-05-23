"""
Chapter 46, Listing 46.18 - Log a Hugging Face pipeline as a transformers flavor.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk

NOTE: this listing provisions or calls managed cloud resources
(endpoints, monitors, feature tables, vector indexes, or similar).
Expect cost for anything long-lived; clean up after use.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Log a Hugging Face pipeline as a transformers flavor.
import mlflow.transformers
from transformers import pipeline

pipe = pipeline("text-classification",
                model="distilbert-base-uncased-finetuned-sst-2-english")

with mlflow.start_run():
    mlflow.transformers.log_model(
        transformers_model=pipe,
        artifact_path="model",
        registered_model_name="main_prod.retail.sentiment_classifier",
        input_example=["This product is excellent!"],
        signature=mlflow.models.infer_signature(
            ["sample input"],
            pipe(["sample input"]),
        ),
    )
