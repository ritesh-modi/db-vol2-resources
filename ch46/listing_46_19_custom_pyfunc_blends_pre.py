"""
Chapter 46, Listing 46.19 - A custom pyfunc that blends a pre-processor, a classifier, and a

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


# A custom pyfunc that blends a pre-processor, a classifier, and a
# business-rule override step. Servable like any other MLflow model.
import mlflow
import mlflow.pyfunc
import pandas as pd

class RetailRiskScorer(mlflow.pyfunc.PythonModel):
    def load_context(self, context):
        import joblib
        # Artifacts are files bundled at log time; paths come via context.
        self.classifier = joblib.load(context.artifacts["classifier"])
        self.thresholds = joblib.load(context.artifacts["thresholds"])

    def _rule_override(self, row, prob):
        # Known VIP customers never get flagged, no matter what the model says.
        if row.get("is_vip"):
            return "low_risk"
        if prob > self.thresholds["high"]:
            return "high_risk"
        if prob > self.thresholds["medium"]:
            return "medium_risk"
        return "low_risk"

    def predict(self, context, model_input):
        df = pd.DataFrame(model_input)
        probs = self.classifier.predict_proba(df[self.classifier.feature_names_in_])[:, 1]
        return pd.Series([self._rule_override(r, p)
                          for (_, r), p in zip(df.iterrows(), probs)])

with mlflow.start_run():
    mlflow.pyfunc.log_model(
        artifact_path="model",
        python_model=RetailRiskScorer(),
        artifacts={
            "classifier": "path/to/classifier.joblib",
            "thresholds": "path/to/thresholds.joblib",
        },
        pip_requirements=["scikit-learn==1.5.0", "joblib", "pandas"],
        registered_model_name="main_prod.retail.risk_scorer",
        signature=mlflow.models.infer_signature(sample_input, sample_output),
    )
