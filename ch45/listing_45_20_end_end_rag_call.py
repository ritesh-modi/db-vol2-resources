"""
Chapter 45, Listing 45.20 - The end-to-end RAG call. This is the function your app imports.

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


# The end-to-end RAG call. This is the function your app imports.
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

def rag_answer(question: str,
               final_k: int = 5,
               endpoint: str = "databricks-meta-llama-3-3-70b-instruct",
               max_tokens: int = 400) -> dict:
    # 1) Retrieve with hybrid search (from Section 45.5).
    chunks = hybrid_retrieve(question, final_k=final_k)

    # 2) Handle the empty-retrieval case explicitly.
    if not chunks:
        return {
            "answer":    "The provided documents do not answer that question.",
            "citations": [],
            "chunks":    [],
        }

    # 3) Build the grounded prompt.
    messages = build_prompt(question, chunks)

    # 4) Call the foundation model with deterministic settings.
    resp = w.serving_endpoints.query(
        name=endpoint,
        messages=messages,
        temperature=0.0,
        max_tokens=max_tokens,
        seed=42,
    )
    answer_text = resp.choices[0]["message"]["content"]

    # 5) Parse citations. The model emits [1], [2], ... referring to the
    #    passages we numbered.
    import re
    cited_indices = sorted({int(m) for m in re.findall(r"\[(\d+)\]", answer_text)})
    citations = [
        {"index":      i,
         "chunk_id":   chunks[i - 1]["chunk_id"],
         "source_doc": chunks[i - 1]["source_doc"]}
        for i in cited_indices if 1 <= i <= len(chunks)
    ]

    return {
        "answer":    answer_text,
        "citations": citations,
        "chunks":    chunks,            # the full retrieved context, for debugging
        "usage":     resp.usage,        # token counts for cost tracking
    }

# Try it.
result = rag_answer("Can I return opened headphones after 2 weeks?")
print("Answer:   ", result["answer"])
print("Citations:", result["citations"])
print("Usage:    ", result["usage"])
