"""
Chapter 45, Listing 45.32 - Step 4: serve the RAG pipeline behind a named endpoint.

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


# Step 4: serve the RAG pipeline behind a named endpoint.
# Registered as an MLflow pyfunc and deployed via the serving SDK.

import mlflow
from mlflow.pyfunc import PythonModel

class RetailRagModel(PythonModel):
    def load_context(self, context):
        from databricks.vector_search.client import VectorSearchClient
        from databricks.sdk import WorkspaceClient
        self.vsc = VectorSearchClient()
        self.w   = WorkspaceClient()
        self.index = self.vsc.get_index(
            "retail-vs-endpoint", "main_prod.retail.rag_chunks_idx")

    def predict(self, context, model_input):
        import pandas as pd
        out = []
        for _, row in pd.DataFrame(model_input).iterrows():
            result = rag_answer_with_guardrails(row["question"])
            out.append({
                "answer":       result["answer"],
                "citations":    result.get("citations", []),
                "refusal":      result.get("refusal_reason"),
            })
        return pd.DataFrame(out)

with mlflow.start_run():
    mlflow.pyfunc.log_model(
        artifact_path="retail_rag",
        python_model=RetailRagModel(),
        registered_model_name="main_prod.retail.retail_rag",
    )

# Promote to @champion, then deploy via the serving SDK (Chapter 43).
# Endpoint name: 'retail-rag'. Callers POST {"question": "..."} and
# receive {"answer": "...", "citations": [...], "refusal": null}.
