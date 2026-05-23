"""
Chapter 41, Listing 41.1 - Create a Genie space via the SDK (same thing the UI does underneath).

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk

NOTE: this listing provisions or calls managed cloud resources.
Expect cost for anything long-lived; clean up after use.

NOTE on the real Genie SDK shape (verified against databricks-sdk 0.110.0):
the `create_space` method takes `(warehouse_id, serialized_space)` plus
optional `title`/`description`/`parent_path` kwargs. `serialized_space` is a
JSON string in protobuf-export format (version 2) that bundles the space's
tables, sample questions, instructions, and example query SQLs together.
There is NO separate `attach_metrics` / `add_knowledge` / `update_permissions`
SDK call — everything goes through the serialized export.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Create a Genie space via the SDK (same thing the UI does underneath).
import json, uuid
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
def _id(): return uuid.uuid4().hex   # 32-char lowercase hex (the server validates this format)

def _table(identifier, description, columns):
    """One table entry; column_configs must be sorted alphabetically by name."""
    return {
        "identifier": identifier,
        "description": [description],
        "column_configs": sorted(
            [{"column_name": n, "description": [d]} for n, d in columns],
            key=lambda c: c["column_name"],
        ),
    }

# The space "export" — tables must be sorted alphabetically by identifier
# (a hard server-side validation, alongside sorted column_configs).
serialized = {
    "version": 2,                                          # export format version 2 is current
    "config": {
        "sample_questions": [
            {"id": _id(), "question": ["What was total revenue by region in 2026?"]},
            {"id": _id(), "question": ["How many orders did each customer place last quarter?"]},
        ],
    },
    "data_sources": {
        "tables": sorted([
            _table("main_prod.retail.dim_customer",
                "Customer dimension.",
                [("customer_id", "Unique customer identifier."),
                 ("country",     "Customer country code (IN, US, GB).")]),
            _table("main_prod.retail.dim_product",
                "Product dimension.",
                [("product_id", "Product identifier."),
                 ("category",   "Product category (Electronics, Apparel, Home, Books).")]),
            _table("main_prod.retail.dim_region",
                "Region dimension.",
                [("region_id",   "Region identifier."),
                 ("region_name", "Human-readable region name.")]),
            _table("main_prod.retail.gold_orders",
                "Order facts. One row per order placed by a customer.",
                [("order_id",     "Unique order identifier."),
                 ("customer_id",  "Joins to dim_customer.customer_id."),
                 ("product_id",   "Joins to dim_product.product_id."),
                 ("region_id",    "Joins to dim_region.region_id."),
                 ("order_date",   "Date the order was placed (primary time dimension)."),
                 ("total_amount", "Revenue from the order in USD."),
                 ("status",       "Order lifecycle status: 'completed' or 'cancelled'.")]),
        ], key=lambda t: t["identifier"]),
    },
    "instructions": {
        "text_instructions": [
            {"id": _id(), "content": ["When the user asks about 'revenue', filter on status = 'completed'. Cancelled orders should be excluded from revenue figures."]},
        ],
        "example_question_sqls": [],
    },
    "benchmarks": {"questions": []},
}

space = w.genie.create_space(
    warehouse_id     = "abc123def456",                     # your SQL warehouse id
    serialized_space = json.dumps(serialized),
    title            = "Retail Analytics",
    description      = "Ask questions of retail orders, customers, and regions.",
)
print(f"Created space: {space.space_id}")

# Permissions are managed via the Workspace API's ACL endpoints, not via a
# `w.genie.update_permissions` method (no such SDK call exists). Use:
#
#   w.permissions.update(
#       request_object_type = "genie",
#       request_object_id   = space.space_id,
#       access_control_list = [
#           AccessControlRequest(group_name="retail-analysts",      permission_level=PermissionLevel.CAN_RUN),
#           AccessControlRequest(group_name="retail-platform-team", permission_level=PermissionLevel.CAN_MANAGE),
#       ],
#   )
#
# Or set permissions through the Genie UI.
