"""
Chapter 45, Listing 45.19 - The grounding prompt, as a reusable string constant.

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


# The grounding prompt, as a reusable string constant.
# Every RAG pipeline in the codebase imports this from one place, so the
# rules do not drift between callers.

GROUNDING_SYSTEM_PROMPT = (
    "You are a grounded assistant. Answer the user's question USING ONLY "
    "the passages provided in the <context> block. Follow these rules:\n"
    "  1. Do not use prior knowledge or training-time facts.\n"
    "  2. Cite the passage index you relied on as [1], [2], etc.\n"
    "  3. If the passages do not cover the question, respond exactly with: "
    '"The provided documents do not answer that question."\n'
    "  4. Do not speculate. Do not paraphrase if a direct quote is clearer.\n"
    "  5. Keep the answer to 2-4 sentences unless the user asks for more."
)

def build_prompt(question: str, chunks: list[dict]) -> list[dict]:
    # Number passages starting at 1; the LLM finds [1], [2] natural to cite.
    passages = "\n\n".join(
        f"[{i+1}] (source={c['source_doc']}) {c['chunk_text']}"
        for i, c in enumerate(chunks)
    )
    user_message = (
        f"<context>\n{passages}\n</context>\n\n"
        f"Question: {question}"
    )
    return [
        {"role": "system", "content": GROUNDING_SYSTEM_PROMPT},
        {"role": "user",   "content": user_message},
    ]
