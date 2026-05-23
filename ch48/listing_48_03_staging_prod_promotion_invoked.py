"""
Chapter 48, Listing 48.3 - The staging-to-prod promotion. Invoked only after a manual approval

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


# The staging-to-prod promotion. Invoked only after a manual approval
# step (a bundle deploy, a PR merge, a release ticket close). The script
# reads the approval artifact, then moves the alias.

def promote_staging_to_prod(approval_ticket: str) -> None:
    '''Move @prod to current @staging, recording the approval ticket.'''
    staging = client.get_model_version_by_alias(UC_NAME, "staging")
    prev    = client.get_model_version_by_alias(UC_NAME, "prod")

    # Tag the outgoing prod with why it is being replaced.
    client.set_model_version_tag(UC_NAME, prev.version,
                                 "superseded_by", staging.version)
    client.set_model_version_tag(UC_NAME, prev.version,
                                 "superseded_at",
                                 str(mlflow.utils.time.get_current_time_millis()))

    # Tag the incoming prod with the approval that authorized the promotion.
    client.set_model_version_tag(UC_NAME, staging.version,
                                 "promoted_to_prod_by", approval_ticket)

    # The actual promotion.
    client.set_registered_model_alias(UC_NAME, "prod", staging.version)

    print(f"Promoted v{staging.version} to @prod. "
          f"Previous @prod (v{prev.version}) remains in the registry.")
