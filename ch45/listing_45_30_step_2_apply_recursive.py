"""
Chapter 45, Listing 45.30 - Step 2: apply recursive chunking to every document. Produces the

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

# Step 2: apply recursive chunking to every document. Produces the
# chunks table that the delta-sync index will follow.

from pyspark.sql import functions as F
from pyspark.sql.types import ArrayType, StringType
import pandas as pd

@F.pandas_udf(ArrayType(StringType()))
def chunk_recursive_udf(col: pd.Series) -> pd.Series:
    return col.apply(lambda t: chunk_recursive(t, chunk_size=2000, overlap=200))

spark.table("main_prod.retail.rag_corpus_raw") \
    .withColumn("chunks", chunk_recursive_udf("raw_text")) \
    .select(
        "source_doc", "source_uri", "category", "locale",
        "last_updated", "status",
        F.posexplode("chunks").alias("chunk_idx", "chunk_text"),
    ) \
    .withColumn("chunk_id",
                F.concat_ws("::", "source_doc", "chunk_idx")) \
    .withColumn("token_count",
                F.expr("cast(length(chunk_text) / 4 as int)")) \
    .withColumn("heading_path", F.lit(None).cast("string")) \
    .withColumn("access_tags", F.array(F.lit("public"))) \
    .write.mode("overwrite") \
    .saveAsTable("main_prod.retail.rag_chunks")
