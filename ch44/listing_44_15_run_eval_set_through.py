"""
Chapter 44, Listing 44.15 - Run the eval set through three candidate models.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: this listing assumes a UC table holding the eval set. Adjust
`EVAL_TABLE` to your own table; the schema needs columns `id`,
`input_text`, `expected_summary`, `category`.
"""

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# Run the eval set through three candidate models, store results as a
# UC table. Chapter 46 (MLflow Evaluation) generalises this pattern; the
# raw loop is this short.
import pandas as pd
from databricks.sdk import WorkspaceClient

w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

EVAL_TABLE   = "main_prod.retail_eval.summariser_eval_set"
RESULT_TABLE = "main_prod.retail_eval.summariser_run_2026_04_22"

eval_df = spark.table(EVAL_TABLE).toPandas()
# Columns: id, input_text, expected_summary, category, difficulty

candidates = [
    "databricks-gemma-3-12b",
    "databricks-meta-llama-3-3-70b-instruct",
    "databricks-gpt-oss-120b",
]

results = []
for _, row in eval_df.iterrows():
    for model in candidates:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user",
                       "content": f"Summarize in one sentence: {row['input_text']}"}],
            max_tokens=80,
        )
        results.append({
            "eval_id":       row["id"],
            "category":      row["category"],
            "model":         model,
            "generated":     resp.choices[0].message.content,
            "expected":      row["expected_summary"],
            "input_tokens":  resp.usage.prompt_tokens,
            "output_tokens": resp.usage.completion_tokens,
        })

spark.createDataFrame(pd.DataFrame(results)).write.mode("overwrite") \
    .saveAsTable(RESULT_TABLE)
