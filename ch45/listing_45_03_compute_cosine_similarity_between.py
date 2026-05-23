"""
Chapter 45, Listing 45.3 - Compute cosine similarity between the query and each candidate chunk.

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


# Compute cosine similarity between the query and each candidate chunk.
# Ranking by cosine is what a vector index does at scale; computing it by
# hand helps build intuition.

import numpy as np

def cosine(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

query   = vectors[0]                      # the return-policy question
variant = vectors[1]                      # a paraphrase of the same intent
unrelated = vectors[2]                    # the Bangalore sentence

print("query vs paraphrase: ", round(cosine(query, variant),   3))
print("query vs unrelated:  ", round(cosine(query, unrelated), 3))
# query vs paraphrase:  0.89
# query vs unrelated:   0.21

# The paraphrase scores high even though it shares only one word with the
# query; the unrelated sentence scores low. That difference is the whole
# point of semantic retrieval: meaning-match beats word-match.
