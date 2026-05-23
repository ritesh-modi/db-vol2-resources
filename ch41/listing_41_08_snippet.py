"""
Chapter 41, Listing 41.8 - extracted listing (consolidated retail Genie space setup).

NOTE: the same caveats from Listing 41.1 apply. There is no
`w.genie.update_permissions(...)` and no `w.genie.attach_metrics(...)`
in databricks-sdk 0.110.0. Tables AND certified metrics both go into the
`data_sources.tables` block of the serialized space; permissions are set
via `w.permissions.update(...)` (or the Genie UI).
"""

from _setup_chapter import bootstrap
bootstrap()


import json, uuid
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
def _id(): return uuid.uuid4().hex

def _t(identifier, desc, columns):
    return {"identifier": identifier, "description": [desc],
            "column_configs": sorted(
                [{"column_name": n, "description": [d]} for n, d in columns],
                key=lambda c: c["column_name"])}

# All seven retail tables + the four certified metric views live in the
# same `tables` list (server requires alphabetical sort by identifier).
serialized = {
    "version": 2,
    "config": {"sample_questions": [{"id": _id(), "question": ["Revenue by region last quarter?"]}]},
    "data_sources": {
        "tables": sorted([
            _t("main_prod.retail.active_customers",
                "Certified metric view: distinct active customers per month.",
                [("month", "First day of month."),
                 ("active_customers", "Count of distinct customers with a completed order.")]),
            _t("main_prod.retail.churn_rate",
                "Certified metric view: monthly customer churn rate.",
                [("month", "First day of month."),
                 ("churn_rate", "Fraction of last-month's actives who did not return.")]),
            _t("main_prod.retail.dim_customer",
                "Customer dimension.",
                [("customer_id", "Unique customer identifier."),
                 ("country", "Customer country code.")]),
            _t("main_prod.retail.dim_date",
                "Date dimension.",
                [("date_id", "Calendar date."),
                 ("fiscal_quarter", "Fiscal quarter the date belongs to.")]),
            _t("main_prod.retail.dim_product",
                "Product dimension.",
                [("product_id", "Product identifier."),
                 ("category", "Product category.")]),
            _t("main_prod.retail.dim_region",
                "Region dimension.",
                [("region_id", "Region identifier."),
                 ("region_name", "Human-readable region name.")]),
            _t("main_prod.retail.gold_orders",
                "Order facts. One row per order placed by a customer.",
                [("order_id", "Unique order identifier."),
                 ("customer_id", "Joins to dim_customer.customer_id."),
                 ("region_id", "Joins to dim_region.region_id."),
                 ("product_id", "Joins to dim_product.product_id."),
                 ("order_date", "Date the order was placed."),
                 ("total_amount", "Revenue in USD."),
                 ("status", "Lifecycle: completed or cancelled.")]),
            _t("main_prod.retail.gold_returns",
                "Order returns.",
                [("return_id", "Unique return identifier."),
                 ("order_id", "Joins to gold_orders.order_id."),
                 ("amount", "Refund amount.")]),
            _t("main_prod.retail.gross_margin",
                "Certified metric view: monthly gross margin percent.",
                [("month", "First day of month."),
                 ("gross_margin", "(revenue - cogs) / revenue.")]),
            _t("main_prod.retail.monthly_revenue",
                "Certified metric view: monthly revenue per region.",
                [("month", "First day of month."),
                 ("region_id", "Region identifier."),
                 ("revenue", "Total revenue in USD.")]),
        ], key=lambda t: t["identifier"])
    },
    "instructions": {"text_instructions": [], "example_question_sqls": []},
    "benchmarks": {"questions": []},
}

space = w.genie.create_space(
    warehouse_id     = "abc123def456",
    serialized_space = json.dumps(serialized),
    title            = "Retail Analytics",
    description      = ("Ask questions about retail orders, customers, regions, "
                        "products, and the certified metrics that measure them."),
)

# Permissions: use w.permissions.update(...), not a nonexistent
# w.genie.update_permissions(...). See 41.1's footer for the canonical
# shape.
