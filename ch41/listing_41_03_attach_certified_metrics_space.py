"""
Chapter 41, Listing 41.3 - Attach certified metrics to the space.

Extracted from the chapter generator script.

NOTE on the real Genie SDK shape (verified against databricks-sdk 0.110.0):
there is NO `w.genie.attach_metrics(...)` method. Certified metrics are not
attached separately — they live inside the `serialized_space` config you
pass to `w.genie.create_space(...)` or `w.genie.update_space(...)`. Metric
views are registered like any other table; the agent treats them as
prefer-this-over-fresh-SQL data sources because they appear in the
`data_sources.tables` list.

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-sdk
"""

from _setup_chapter import bootstrap
bootstrap()


# Certified metrics are added by listing the metric views in the
# `data_sources.tables` block of the serialized space — exactly the
# same shape as a regular table entry. Append these to the `tables`
# array in Listing 41.1, then re-call create_space (or update_space).
metric_entries = [
    {
        "identifier": "main_prod.retail.monthly_revenue",
        "description": ["Certified metric view: monthly revenue per region."],
        "column_configs": [
            {"column_name": "month",      "description": ["First day of the calendar month."]},
            {"column_name": "region_id",  "description": ["Region identifier; joins to dim_region.region_id."]},
            {"column_name": "revenue",    "description": ["Total revenue in USD."]},
        ],
    },
    {
        "identifier": "main_prod.retail.active_customers",
        "description": ["Certified metric view: distinct active customers per month."],
        "column_configs": [
            {"column_name": "month",             "description": ["First day of the month."]},
            {"column_name": "active_customers",  "description": ["Count of distinct customers with a completed order."]},
        ],
    },
    {
        "identifier": "main_prod.retail.churn_rate",
        "description": ["Certified metric view: monthly customer churn rate."],
        "column_configs": [
            {"column_name": "month",       "description": ["First day of the month."]},
            {"column_name": "churn_rate",  "description": ["Fraction of last-month's actives who did not return."]},
        ],
    },
    {
        "identifier": "main_prod.retail.gross_margin",
        "description": ["Certified metric view: monthly gross margin percent."],
        "column_configs": [
            {"column_name": "month",         "description": ["First day of the month."]},
            {"column_name": "gross_margin",  "description": ["(revenue - cogs) / revenue."]},
        ],
    },
]
# Then update the space:
#   serialized["data_sources"]["tables"].extend(metric_entries)
#   serialized["data_sources"]["tables"].sort(key=lambda t: t["identifier"])
#   w.genie.update_space(space_id=<id>, serialized_space=json.dumps(serialized))
#
# With these metric entries in the space's data sources, the agent prefers
# the metric's definition over generating fresh SQL — consumers get the same
# number whether they ask from Genie, a dashboard, or a notebook.
