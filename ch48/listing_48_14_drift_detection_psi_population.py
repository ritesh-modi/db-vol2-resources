"""
Chapter 48, Listing 48.14 - Drift detection with PSI (Population Stability Index). The one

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

# Drift detection with PSI (Population Stability Index). The one
# number most teams use as their daily drift gauge.

import numpy as np

def psi(reference: np.ndarray, current: np.ndarray, bins: int = 10) -> float:
    '''Compute PSI comparing current distribution to reference.'''
    edges = np.quantile(reference, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf

    ref_counts, _ = np.histogram(reference, bins=edges)
    cur_counts, _ = np.histogram(current,   bins=edges)

    ref_pct = (ref_counts + 1) / (len(reference) + bins)   # Laplace smoothing
    cur_pct = (cur_counts + 1) / (len(current)   + bins)

    return float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))

# A daily drift report on a specific feature.
reference = spark.table("main_prod.retail.user_features") \
    .filter("feature_ts BETWEEN '2026-01-01' AND '2026-01-31'") \
    .select("spend_30d").toPandas()["spend_30d"].values

today = spark.table("main_prod.retail.user_features") \
    .filter("feature_ts >= current_date() - INTERVAL 1 DAY") \
    .select("spend_30d").toPandas()["spend_30d"].values

value = psi(reference, today)
print(f"PSI for spend_30d: {value:.3f}")
# 0.000-0.099: stable
# 0.100-0.249: moderate shift
# 0.250+:      material shift; investigate and consider retrain
