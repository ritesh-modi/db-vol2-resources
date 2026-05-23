"""
Chapter 45, Listing 45.5 - Normalization. Two equivalent forms: numpy for offline code,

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


# Normalization. Two equivalent forms: numpy for offline code,
# torch.nn.functional.normalize for models that already live in torch.

import numpy as np

def normalize(v: np.ndarray) -> np.ndarray:
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

# Inside a retrieval pipeline:
raw = np.array(embedding_endpoint_response)   # (n, d) floats
unit = normalize(raw)

# Check a row: L2 norm should be 1.0 to within floating-point noise.
assert np.isclose(np.linalg.norm(unit[0]), 1.0, atol=1e-6)

# Once normalized, cosine(q, c) is just q @ c. Vector Search stores
# vectors in whatever form the endpoint returned; queries should match.
