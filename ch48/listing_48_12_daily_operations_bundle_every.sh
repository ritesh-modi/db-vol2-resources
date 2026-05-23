# DEPLOY WITH: chmod +x <this file> && ./<this file>    # requires DATABRICKS_HOST/TOKEN env vars
#
# Chapter 48, Listing 48.12 - Daily operations on the bundle. Every one is a CLI call.
#
# Extracted from the chapter generator script.

# Daily operations on the bundle. Every one is a CLI call.

# Validate the bundle against the workspace before deploying.
databricks bundle validate -t prod

# Deploy all resources (jobs, endpoints, monitors).
databricks bundle deploy -t prod

# Run the training job manually (not on schedule).
databricks bundle run weekly_training -t prod

# Promote manually from staging to prod (wraps the MLflow alias move).
databricks bundle run promote_staging_to_prod -t prod -- --ticket REL-2026-042

# Rollback: the opposite alias move. Expressed as a parametrized job.
databricks bundle run rollback -t prod -- --reason "challenger guardrail"

# Destroy: remove every resource in the bundle from the workspace.
# Only used when retiring a model entirely.
databricks bundle destroy -t prod
