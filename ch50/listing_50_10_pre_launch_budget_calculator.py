"""
Chapter 50, Listing 50.10 - The pre-launch budget calculator. Run it in a notebook before you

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


# The pre-launch budget calculator. Run it in a notebook before you
# launch; paste the output into the PR description.

def budget(
    dataset_rows:          int,
    epochs:                int,
    tokens_per_row:        int,
    gpus:                  int,
    throughput_per_gpu:    float,      # tokens/sec from a profiling run
    scale_efficiency:      float = 0.8,
    hourly_rate_per_gpu:   float = None,   # fill from the GPU type's price page
) -> dict:
    total_tokens = dataset_rows * tokens_per_row * epochs
    effective_throughput = gpus * throughput_per_gpu * scale_efficiency
    seconds   = total_tokens / effective_throughput
    hours     = seconds / 3600

    return {
        "total_tokens":         f"{total_tokens:,.0f}",
        "effective_toks_per_s": f"{effective_throughput:,.0f}",
        "wall_clock_hours":     round(hours, 2),
        "gpu_hours":            round(hours * gpus, 2),
        "dollars":              round(hours * gpus * hourly_rate_per_gpu, 0)
                                if hourly_rate_per_gpu else None,
    }

# A concrete example: fine-tune a 3B model on 200K retail reviews.
print(budget(
    dataset_rows       = 200_000,
    epochs             = 3,
    tokens_per_row     = 400,       # measured on a sample
    gpus               = 4,
    throughput_per_gpu = 1_400,     # tokens/sec on A100, measured
    scale_efficiency   = 0.85,
    # hourly_rate_per_gpu left unfilled; plug in current GPU price.
))
# {'total_tokens': '240,000,000', 'effective_toks_per_s': '4,760',
#  'wall_clock_hours': 14.01, 'gpu_hours': 56.03, 'dollars': None}
