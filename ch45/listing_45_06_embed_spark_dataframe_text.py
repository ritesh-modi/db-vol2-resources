"""
Chapter 45, Listing 45.6 - Embed a Spark DataFrame of text chunks in batches.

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

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# Embed a Spark DataFrame of text chunks in batches.
# Runs as a pandas_udf so the embedding calls fan out across executors.

import pandas as pd
from pyspark.sql import functions as F
from pyspark.sql.types import ArrayType, FloatType
from databricks.sdk import WorkspaceClient

BATCH_SIZE = 64           # how many texts per endpoint call; endpoints cap at 96-128

@F.pandas_udf(ArrayType(FloatType()))
def embed_batch(col: pd.Series) -> pd.Series:
    w = WorkspaceClient()                   # one client per executor task
    vectors = [None] * len(col)
    for start in range(0, len(col), BATCH_SIZE):
        chunk = col.iloc[start:start + BATCH_SIZE].tolist()
        resp = w.serving_endpoints.query(
            name="databricks-gte-large-en",
            input=chunk,
        )
        for i, data in enumerate(resp.data):
            vectors[start + i] = data["embedding"]
    return pd.Series(vectors)

# Run it on a DataFrame of text chunks. Output: same rows, plus an
# embedding column. Persist to UC; Vector Search (direct-access) or a
# downstream cosine scan can use it.
spark.table("main_prod.retail.policy_chunks_raw") \
    .withColumn("embedding", embed_batch(F.col("chunk_text"))) \
    .write.mode("overwrite").saveAsTable("main_prod.retail.policy_chunks_embedded")

# At 64 rows per batch and ~20 concurrent executors, a corpus of 1M
# chunks embeds in minutes rather than hours. Do not batch larger than
# the endpoint's cap; the call fails and the pandas_udf partition retries.
