"""
Chapter 46, Listing 46.15 - LLM-as-judge eval via mlflow.evaluate for a RAG pipeline.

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

# LLM-as-judge eval via mlflow.evaluate for a RAG pipeline.
import mlflow
from mlflow.metrics.genai import (
    answer_correctness,
    answer_relevance,
    faithfulness,
    make_genai_metric,
)

judge_endpoint = "endpoints:/databricks-meta-llama-3-3-70b-instruct"

# Built-in judge metrics. Each is one line.
correctness = answer_correctness(model=judge_endpoint)
relevance   = answer_relevance(model=judge_endpoint)
faith       = faithfulness(model=judge_endpoint)

# Custom judge metric: 'brand voice'. Define the rubric; MLflow handles
# the judge call, score parsing, and aggregation.
brand_voice = make_genai_metric(
    name="brand_voice",
    definition=(
        "Does the answer match Contoso Retail's brand voice: concise, "
        "helpful, and factual; no exclamation points; no emojis?"
    ),
    grading_prompt=(
        "Score 1.0 if the answer matches the brand voice. "
        "Score 0.5 if partially matches. Score 0.0 if it clearly violates. "
        "Return strict JSON {\"score\": <float>, \"justification\": \"...\"}."
    ),
    model=judge_endpoint,
    grading_context_columns=["question"],
    parameters={"temperature": 0.0, "max_tokens": 200},
    aggregations=["mean", "variance"],
    greater_is_better=True,
)

# Eval DataFrame columns:
#   question (str), retrieved_context (list[str]), answer (str),
#   expected_answer (str)
eval_df = spark.table("main_prod.retail_eval.rag_eval_set").toPandas()

with mlflow.start_run(run_name="eval_rag_2026_04_22"):
    result = mlflow.evaluate(
        data=eval_df,
        predictions="answer",
        targets="expected_answer",
        model_type="question-answering",
        extra_metrics=[correctness, relevance, faith, brand_voice],
    )

print(result.metrics)
# {"answer_correctness_mean": 0.84, "answer_relevance_mean": 0.91,
#  "faithfulness_mean": 0.88, "brand_voice_mean": 0.76, ...}
