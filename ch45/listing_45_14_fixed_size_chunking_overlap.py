"""
Chapter 45, Listing 45.14 - Fixed-size chunking with overlap. Runs on any text column.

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

# Fixed-size chunking with overlap. Runs on any text column.
# Token-based approximation: 4 characters per English token is the
# usual rough estimate.

def chunk_fixed(text: str,
                chunk_size_tokens: int = 512,
                overlap_tokens: int   = 64) -> list[str]:
    # Approximation: 1 token ~ 4 characters for English prose.
    size = chunk_size_tokens * 4
    step = (chunk_size_tokens - overlap_tokens) * 4
    chunks = []
    for start in range(0, len(text), step):
        end = min(start + size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
    return chunks

# Example: a 3,000-character document produces 3-4 chunks.
doc_text = open("returns_policy.md").read()   # 3000 chars
pieces = chunk_fixed(doc_text, chunk_size_tokens=512, overlap_tokens=64)
for i, p in enumerate(pieces):
    print(f"chunk {i}: {len(p)} chars, preview: {p[:80]}...")

# Apply at scale via a pandas_udf for distributed chunking.
import pandas as pd
from pyspark.sql import functions as F
from pyspark.sql.types import ArrayType, StringType

@F.pandas_udf(ArrayType(StringType()))
def chunk_udf(col: pd.Series) -> pd.Series:
    return col.apply(lambda t: chunk_fixed(t, 512, 64))

spark.table("main_prod.retail.raw_docs") \
    .withColumn("chunks", chunk_udf("text")) \
    .select("doc_id", F.posexplode("chunks").alias("chunk_idx", "chunk_text")) \
    .withColumn("chunk_id", F.concat_ws("::", "doc_id", "chunk_idx")) \
    .write.saveAsTable("main_prod.retail.chunks_fixed")
