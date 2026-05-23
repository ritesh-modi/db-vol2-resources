"""
Chapter 45, Listing 45.26 - LLM-as-judge for faithfulness and relevance.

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

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# LLM-as-judge for faithfulness and relevance.
from databricks.sdk import WorkspaceClient
import json, pandas as pd

w = WorkspaceClient()

JUDGE_PROMPT = '''You are an evaluator for a retrieval-augmented QA system.
Given a user's question, the passages retrieved, and the generated answer,
score the answer on two axes:

FAITHFULNESS (0.0 to 1.0): Is every claim in the answer supported by the
passages? Deduct for unsupported claims. Score 1.0 only if the answer
makes no claim not present in the passages.

RELEVANCE (0.0 to 1.0): Does the answer address the user's question?
Deduct for off-topic material, padding, or non-answers.

Respond with JSON: {"faithfulness": <float>, "relevance": <float>,
                    "unsupported_claims": [...]}.'''

def judge_answer(question: str, passages: list[str], answer: str) -> dict:
    ctx = "\n\n".join(f"[{i+1}] {p}" for i, p in enumerate(passages))
    user_msg = (f"QUESTION: {question}\n\n"
                f"PASSAGES:\n{ctx}\n\n"
                f"ANSWER: {answer}")
    resp = w.serving_endpoints.query(
        name="databricks-meta-llama-3-3-70b-instruct",            # judge must be capable
        messages=[
            {"role": "system", "content": JUDGE_PROMPT},
            {"role": "user",   "content": user_msg},
        ],
        response_format={"type": "json_object"},
        temperature=0.0,
        max_tokens=500,
        seed=42,
    )
    return json.loads(resp.choices[0]["message"]["content"])

# End-to-end answer eval across the full eval set.
def evaluate_answers(eval_table: str) -> pd.DataFrame:
    eval_df = spark.table(eval_table).toPandas()
    rows = []
    for _, row in eval_df.iterrows():
        if row["must_refuse"]:
            # For refusals, score: did the system actually refuse?
            actual = rag_answer_with_guardrails(row["question"])
            refused = actual["answer"].startswith("The provided documents")
            rows.append({"question_id": row["question_id"],
                         "refusal_correct": refused,
                         "faithfulness": 1.0 if refused else 0.0,
                         "relevance":    1.0 if refused else 0.0})
            continue

        actual = rag_answer(row["question"])
        passages = [c["chunk_text"] for c in actual["chunks"]]
        j = judge_answer(row["question"], passages, actual["answer"])
        rows.append({"question_id": row["question_id"],
                     "faithfulness": j["faithfulness"],
                     "relevance":    j["relevance"],
                     "unsupported":  len(j.get("unsupported_claims", []))})
    return pd.DataFrame(rows)

scores = evaluate_answers("main_prod.retail_eval.rag_eval_set")
print("mean faithfulness:", scores["faithfulness"].mean())
print("mean relevance:   ", scores["relevance"].mean())
