"""
Chapter 50, Listing 50.11 - Memory estimation. Run before launching any new configuration.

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


# Memory estimation. Run before launching any new configuration.

def memory_gb(
    params_billion:  float,
    bytes_per_param: int = 2,          # 2 for bf16/fp16, 4 for fp32
    optimizer_bytes_per_param: int = 8, # AdamW: 2 moments * 4 bytes
    batch:           int = 8,
    seq_len:         int = 1024,
    hidden:          int = 4096,
    layers:          int = 32,
    activations_bytes_per_token: int = 4,   # rough for bf16 tranformer
) -> dict:
    p = params_billion * 1e9
    params_gb     = p * bytes_per_param          / 1e9
    grads_gb      = p * bytes_per_param          / 1e9
    optimizer_gb  = p * optimizer_bytes_per_param / 1e9
    activations_gb = (batch * seq_len * hidden * layers
                      * activations_bytes_per_token) / 1e9
    total_gb = params_gb + grads_gb + optimizer_gb + activations_gb
    return {
        "params_gb":      round(params_gb, 1),
        "grads_gb":       round(grads_gb, 1),
        "optimizer_gb":   round(optimizer_gb, 1),
        "activations_gb": round(activations_gb, 1),
        "total_gb":       round(total_gb, 1),
    }

# Examples
print(memory_gb(params_billion=7, batch=8))
# {'params_gb': 14.0, 'grads_gb': 14.0, 'optimizer_gb': 56.0,
#  'activations_gb': 4.3, 'total_gb': 88.3}

print(memory_gb(params_billion=0.3, batch=32))   # small 300M model fits easily
