"""
Chapter 46, Listing 46.11 - Automatic tracing for supported GenAI libraries.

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


# Automatic tracing for supported GenAI libraries.
import mlflow

# Turn it on once per notebook or job. All downstream calls through these
# libraries auto-generate spans.
mlflow.langchain.autolog()
mlflow.openai.autolog()        # also applies to External Model OpenAI proxies
mlflow.anthropic.autolog()

# Any call from here on creates a trace.
# For example, a vanilla OpenAI-style chat call:
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()
resp = w.serving_endpoints.query(
    name="databricks-meta-llama-3-3-70b-instruct",
    messages=[{"role": "user", "content": "Summarize that review."}],
)
# A trace is recorded: root span with inputs (messages), outputs (completion),
# latency, and token usage. Visible in the Experiments UI under the Traces tab.
