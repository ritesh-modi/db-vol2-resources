"""
Chapter 43, Listing 43.6 - Call a built-in Foundation Model API endpoint from Python.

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


# Call a built-in Foundation Model API endpoint from Python.
import os, json, requests

HOST  = os.environ["DATABRICKS_HOST"]
TOKEN = os.environ["DATABRICKS_TOKEN"]

url = f"{HOST}/serving-endpoints/databricks-meta-llama-3-3-70b-instruct/invocations"
headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

payload = {
    "messages": [
        {"role": "system",
         "content": "You are a concise retail assistant."},
        {"role": "user",
         "content": "Summarize in one sentence: 'Arrived broken, refund issued.'"}
    ],
    "max_tokens": 80,
    "temperature": 0.2,
}

resp = requests.post(url, headers=headers, data=json.dumps(payload), timeout=30)
resp.raise_for_status()
body = resp.json()
print(body["choices"][0]["message"]["content"])
# 'The item arrived damaged and a refund was processed.'
print(body["usage"])
# {"prompt_tokens": 38, "completion_tokens": 14, "total_tokens": 52}
