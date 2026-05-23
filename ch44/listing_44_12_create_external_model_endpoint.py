"""
Chapter 44, Listing 44.12 - Create an External Model endpoint that proxies to OpenAI's GPT-5.4 mini.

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

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Create an External Model endpoint that proxies to OpenAI's GPT-5.4 mini.
# The API key lives in Azure Key Vault and is referenced through a UC secret.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import (
    EndpointCoreConfigInput,
    ServedEntityInput,
    ExternalModel,
    ExternalModelProvider,
    OpenAiConfig,
)

w = WorkspaceClient()

external_config = EndpointCoreConfigInput(
    name="openai-gpt-5-4-mini-proxy",
    served_entities=[
        ServedEntityInput(
            name="gpt-5-4-mini",
            external_model=ExternalModel(
                provider=ExternalModelProvider.OPENAI,
                name="gpt-5-4-mini",
                task="llm/v1/chat",
                openai_config=OpenAiConfig(
                    openai_api_key="{{secrets/retail-prod-vault/openai-key}}",
                    openai_organization="org_contoso_retail",
                ),
            ),
        )
    ],
)

w.serving_endpoints.create_and_wait(
    name="openai-gpt-5-4-mini-proxy",
    config=external_config,
)
print("External Model endpoint openai-gpt-5-4-mini-proxy is READY.")
