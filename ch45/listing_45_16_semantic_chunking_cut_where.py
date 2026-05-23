"""
Chapter 45, Listing 45.16 - Semantic chunking: cut where consecutive sentences' similarity drops.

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


# Semantic chunking: cut where consecutive sentences' similarity drops.
import numpy as np
from databricks.sdk import WorkspaceClient

def chunk_semantic(text: str,
                   break_percentile: float = 90.0,
                   min_chunk_chars: int    = 300) -> list[str]:
    # Simple sentence split. Real pipelines use spaCy or nltk for edge cases.
    import re
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
    if len(sentences) < 2:
        return [text]

    w = WorkspaceClient()
    resp = w.serving_endpoints.query(
        name="databricks-gte-large-en",
        input=sentences,
    )
    V = np.array([d["embedding"] for d in resp.data])
    V = V / np.linalg.norm(V, axis=1, keepdims=True)

    # Similarity between each pair of consecutive sentences.
    sims = (V[:-1] * V[1:]).sum(axis=1)
    # A drop is a LOW similarity between neighbors. Cut at the lowest
    # (break_percentile)% of scores; e.g., 90 means "cut at the weakest 10%".
    threshold = np.percentile(sims, 100 - break_percentile)

    chunks, current = [], sentences[0]
    for i, sim in enumerate(sims):
        if sim < threshold and len(current) >= min_chunk_chars:
            chunks.append(current)
            current = sentences[i + 1]
        else:
            current += " " + sentences[i + 1]
    if current:
        chunks.append(current)
    return chunks

# Semantic chunking shines on unstructured text where paragraph breaks
# are unreliable. On well-structured docs, recursive usually wins.
