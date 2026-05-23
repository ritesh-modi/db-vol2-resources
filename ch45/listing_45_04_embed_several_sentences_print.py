"""
Chapter 45, Listing 45.4 - Embed several sentences and print the full pairwise distance matrix.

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


# Embed several sentences and print the full pairwise distance matrix.
# Patterns you should see:
#   - Paraphrases score very high (0.85-0.95).
#   - Topic-neighbors score moderately (0.5-0.8).
#   - Unrelated sentences score low (0.1-0.3).

import numpy as np
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

sentences = [
    "How do I return my headphones?",                          # 0: original
    "What is the process for sending back my headphones?",     # 1: paraphrase
    "Can I get a refund on my earbuds?",                       # 2: topic-related
    "What is the warranty on my TV?",                          # 3: same domain
    "The weather in Bangalore is pleasant in autumn.",         # 4: unrelated
    "Spark's catalyst optimiser rewrites query plans.",        # 5: very unrelated
]

resp = w.serving_endpoints.query(
    name="databricks-gte-large-en",
    input=sentences,
)
V = np.array([d["embedding"] for d in resp.data])
# Normalize so cosine is just a dot product.
V = V / np.linalg.norm(V, axis=1, keepdims=True)

# Pairwise cosine similarity matrix.
sim = V @ V.T

print("     " + "  ".join(f"s{i}" for i in range(len(sentences))))
for i, row in enumerate(sim):
    print(f"s{i}:  " + "  ".join(f"{v:.2f}" for v in row))

# Representative matrix:
#         s0     s1     s2     s3     s4     s5
# s0:  1.00   0.91   0.72   0.41   0.08   0.03
# s1:  0.91   1.00   0.69   0.39   0.07   0.03
# s2:  0.72   0.69   1.00   0.43   0.11   0.05
# s3:  0.41   0.39   0.43   1.00   0.12   0.06
# s4:  0.08   0.07   0.11   0.12   1.00   0.18
# s5:  0.03   0.03   0.05   0.06   0.18   1.00
