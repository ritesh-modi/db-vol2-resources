"""
Chapter 50, Listing 50.15 - Deploy the fine-tuned model behind a Model Serving endpoint.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: `served_entities[].entity_alias` is **not** a real field — the SDK
dataclass `ServedEntityInput` has `entity_name`, `entity_version`,
`name`, `workload_size`, `workload_type`, etc., but no `entity_alias`.
To pin to a UC model alias, append the alias to the entity name as
`<catalog>.<schema>.<model>@<alias>` (the @alias suffix is how Model
Serving resolves the UC alias).
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Deploy the fine-tuned model behind a Model Serving endpoint.
# One served entity pointing at the UC model's @prod alias; GPU workload
# for LLM inference.
import mlflow.deployments
client = mlflow.deployments.get_deploy_client("databricks")

client.create_endpoint(
    name="retail-sentiment",
    config={
        "served_entities": [{
            "name": "prod",
            "entity_name":  "main_prod.retail.sentiment_llm@prod",   # @alias pins the UC alias
            "workload_size": "Small",
            "workload_type": "GPU_SMALL",       # LLM inference wants a GPU
            "scale_to_zero_enabled": True,      # fine-tuned classifier: low traffic OK
            "min_provisioned_concurrency": 0,
            "max_provisioned_concurrency": 4,
        }],
        "auto_capture_config": {
            "catalog_name":      "main_prod",
            "schema_name":       "retail_ops",
            "table_name_prefix": "sentiment_inference",
            "enabled":           True,
        },
    },
)
