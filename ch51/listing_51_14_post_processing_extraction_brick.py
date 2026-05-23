"""
Chapter 51, Listing 51.14 - Post-processing the Extraction Brick output with business rules.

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


# Post-processing the Extraction Brick output with business rules.
# Expressed as a Python UDF so the SDP pipeline can call it inline.

from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, BooleanType,
)

OUTPUT_SCHEMA = StructType([
    StructField("issue_type",        StringType()),
    StructField("severity",          IntegerType()),
    StructField("refund_requested",  BooleanType()),
    StructField("product_mentioned", StringType()),
    StructField("product_sku",       StringType()),
])

@F.udf(returnType=OUTPUT_SCHEMA)
def apply_business_rules(extracted, customer_id, product_sku):
    fields = dict(extracted.asDict()) if extracted else {}

    # Rule 1: downgrade severity on certain cosmetic issue types.
    if fields.get("issue_type") == "wrong_color" and fields.get("severity", 0) > 2:
        fields["severity"] = 2

    # Rule 2: veto refund_requested for flagged abusers.
    if is_flagged_abuser(customer_id):
        fields["refund_requested"] = False

    # Rule 3: fill in product name from catalog if only SKU came back.
    if fields.get("product_sku") and not fields.get("product_mentioned"):
        fields["product_mentioned"] = product_name_from_catalog(
            fields["product_sku"]
        )

    return tuple(fields.get(k) for k in [
        "issue_type", "severity", "refund_requested",
        "product_mentioned", "product_sku"
    ])
