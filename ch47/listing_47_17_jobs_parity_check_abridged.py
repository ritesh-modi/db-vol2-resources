"""
Chapter 47, Listing 47.17 - jobs/parity_check(abridged)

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

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# jobs/parity_check.py (abridged)
# Scheduled nightly. Writes mismatch count to a UC Delta table; the
# existing monitoring dashboard watches that table and alerts on spikes.

from datetime import datetime
from pyspark.sql import functions as F

mismatches = run_parity_check(...)     # function from Section 47.8

spark.createDataFrame([{
    "run_ts":            datetime.utcnow().isoformat(),
    "feature_table":     "main_prod.retail.user_features",
    "n_sampled":         SAMPLE_SIZE * len(FEATURES),
    "n_mismatched":      len(mismatches),
    "mismatch_rate":     len(mismatches) / (SAMPLE_SIZE * len(FEATURES)),
}]).write.mode("append").saveAsTable("main_prod.retail_ops.parity_runs")

if len(mismatches) / (SAMPLE_SIZE * len(FEATURES)) > 0.001:
    raise RuntimeError(
        f"Parity rate above 0.1%: {len(mismatches)} mismatches."
    )
