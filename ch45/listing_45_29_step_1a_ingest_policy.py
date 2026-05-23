"""
Chapter 45, Listing 45.29 - Step 1a: ingest policy markdown from ADLS into UC.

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

# Step 1a: ingest policy markdown from ADLS into UC.
policies_df = (
    spark.read.text("abfss://docs@contosoretaillake.dfs.core.windows.net/policies/")
         .selectExpr("_metadata.file_path AS source_uri",
                     "value AS raw_text")
         .withColumn("source_doc", F.expr(
             "regexp_extract(source_uri, '.*/([^/]+)$', 1)"))
         .withColumn("category",   F.lit("policy"))
         .withColumn("locale",     F.lit("en-IN"))
         .withColumn("last_updated", F.current_timestamp())
         .withColumn("status",     F.lit("live"))
)

# Step 1b: product descriptions come from the merchandising team's table.
products_df = spark.table("main_prod.retail.products") \
    .select(
        F.col("product_id").alias("source_doc"),
        F.concat_ws(" ", F.col("product_name"), F.col("description"),
                    F.col("features"), F.col("specs")).alias("raw_text"),
        F.lit(None).cast("string").alias("source_uri"),
        F.col("category"),
        F.col("locale"),
        F.col("last_updated"),
        F.lit("live").alias("status"),
    )

# Step 1c: FAQ table maintained by customer support.
faq_df = spark.table("main_prod.retail.faq") \
    .select(
        F.col("faq_id").alias("source_doc"),
        F.concat_ws("\n\n", F.col("question"), F.col("answer")).alias("raw_text"),
        F.lit(None).cast("string").alias("source_uri"),
        F.col("category"),
        F.col("locale"),
        F.col("last_reviewed").alias("last_updated"),
        F.lit("live").alias("status"),
    )

# Union into one raw corpus table.
raw_corpus = policies_df.unionByName(products_df).unionByName(faq_df)
raw_corpus.write.mode("overwrite").saveAsTable("main_prod.retail.rag_corpus_raw")
