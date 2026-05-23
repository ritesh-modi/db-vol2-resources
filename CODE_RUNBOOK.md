# Code Runbook

This is the operator's guide for the extracted code listings under
`v3/code/ch*` and `v4/code/ch*`. Most files are ordinary Python and
run with `python3 listing_XX.py` once Databricks credentials are set.
A significant subset cannot be run that way, no matter what setup
happens inside the file, because they are **deploy artifacts** rather
than scripts. This document explains what each of those artifacts is,
why `python3 ...` does not run them, and the exact command that does.

## 0. Preflight: environment

Every listing assumes:

```bash
export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
export DATABRICKS_TOKEN=dapi...                      # personal access token
# or use OAuth M2M with DATABRICKS_CLIENT_ID + DATABRICKS_CLIENT_SECRET
```

Install the dependencies that show up across the corpus (one-time):

```bash
pip install \
    pyspark \
    databricks-sdk \
    databricks-cli \
    databricks-connect \
    databricks-feature-engineering \
    mlflow \
    xgboost \
    psycopg[binary] \
    streamlit \
    "databricks-vectorsearch>=0.42"
```

Install the non-Python CLI tools these artifacts need:

```bash
brew install databricks/tap/databricks    # Databricks CLI (v0.200+)
brew install terraform                    # for .tf files
brew install looker                       # optional; only for LookML validation
gh auth login                             # if you push GitHub Actions workflows
```

Workspace permissions you will hit at least once:

- `CREATE CATALOG` on the metastore, or an existing catalog with
  `CREATE SCHEMA` (the per-chapter `_setup_chapter.py` creates catalogs
  if your account allows it; otherwise edit `_CHAPTER_CATALOGS` to
  point at an existing catalog and drop the `CREATE CATALOG` calls).
- `MANAGE` on the schemas the listing writes to (Tier A/B).
- `CREATE MODEL` / `CREATE FUNCTION` on the target schema (Tier B).
- `CREATE SERVING ENDPOINT` (Tier B, serving chapters).
- `CREATE MONITOR` (Tier B, Lakehouse Monitoring chapters).

---

## 1. Tier A and B listings: Python you just run

The `.py` files with a `TIER A:` or `TIER B:` header at the top of their
docstring run directly. They call `bootstrap()` from
`_setup_chapter.py`, which creates the catalogs, schemas, and
sample-data Delta tables the listing reads from.

```bash
cd databricks/v4/code/ch22
python3 listing_22_01_identical_volume_2_listing.py
```

Tier B listings provision **real, billable, persistent** cloud
resources (endpoints, feature tables, monitors, vector indexes,
Lakebase instances). They are not free. Clean them up when you are
done, either through the Databricks UI or via the SDK; see the
`Cleanup` section at the end of this document.

---

## 2. Tier C artifacts: what they are and how to deploy them

Every Tier C file has a `DEPLOY WITH:` or `HOW TO RUN` block at the
top explaining its own specific deployment path. The sections below
add the concepts and the full command for each artifact class.

### 2.1 SDP pipeline source files (`@dlt.table`, `@dlt.view`)

**What it is.** A Python file whose top-level definitions are
decorated with `@dlt.table` or `@dlt.view`. The `dlt` module is not a
generic pip package; it is a runtime symbol that the **Spark
Declarative Pipelines** engine injects when it loads your file as the
source of a pipeline. Outside SDP, the `_runtime.py` shim supplies a
no-op stub so the file imports, but the stub decorator does nothing.
**There is no way to make `python3 this_file.py` run an SDP pipeline;
SDP is what runs the pipeline.**

**How to deploy a single SDP file.**

```bash
# 1. Upload the file to your workspace
databricks workspace import_dir databricks/v4/code/ch54 /Workspace/retail/ch54

# 2. Create a pipeline that points at it
databricks pipelines create --json '{
    "name": "ch54_bronze_pipeline",
    "catalog": "main",
    "target": "default",
    "libraries": [{
        "notebook": {"path": "/Workspace/retail/ch54/listing_54_01_bronze_ingestion.py"}
    }],
    "continuous": false,
    "development": true
}'

# 3. Start an update
databricks pipelines start-update --pipeline-id <id-returned-by-step-2>
```

**How to deploy via the chapter's bundle (the recommended path).**
Chapters 31, 32, 54 ship a DAB bundle that includes the SDP pipelines.
See section 2.2 for how to deploy a bundle; the pipeline then deploys
as part of the bundle rather than by itself.

**Cost note.** An SDP pipeline uses compute while it runs. In
`development: true` mode it does not auto-terminate; explicitly
stop it with `databricks pipelines stop --pipeline-id <id>` or
delete it with `databricks pipelines delete`.

**Chapters containing SDP files:** 31 (4), 32 (10), 42 (2), 47 (1),
51 (1), 54 (2).

### 2.2 DAB bundle YAML (`resources: model_serving_endpoints`, `resources: pipelines`, `resources: apps`, etc.)

**What it is.** A Databricks Asset Bundle resource file. The
top-level `databricks.yml` describes the bundle; files under
`resources/*.yml` describe each job, pipeline, endpoint, dashboard,
or app the bundle owns. A single `databricks bundle deploy` turns
every YAML in the bundle into live workspace objects atomically.

**How to deploy.** The YAML files in this repo are fragments of a
real bundle; you need a `databricks.yml` at the bundle root that
includes them. The one from Chapter 54, listing 54.12, is a
drop-in:

```bash
mkdir retail-bundle && cd retail-bundle

# Top-level bundle config (use listing 54.12 as the starting point)
cp ../databricks/v4/code/ch54/listing_54_12_databricks.yml databricks.yml

# Drop each resource YAML under resources/
mkdir -p resources/{jobs,pipelines,serving,apps,monitors}
cp ../databricks/v4/code/ch54/listing_54_05_endpoint.yml resources/serving/recommender.yml
cp ../databricks/v4/code/ch54/listing_54_09_app_bundle.yml resources/apps/support.yml
# ... etc.

# Validate, then deploy
databricks bundle validate --target dev
databricks bundle deploy --target dev
```

**Running a pipeline or job from the bundle:**

```bash
databricks bundle run <resource-name> --target dev
```

**Chapters containing DAB bundle YAML:** 27 (1), 31 (4), 32 (4),
33 (6), 34 (3), 35 (1), 44 (1), 48 (1), 49 (2), 50 (1), 52 (1), 54 (3).

### 2.3 Lakeflow Job YAML (task definitions with `task_key`, `notebook_task`, `pipeline_task`)

**What it is.** A fragment of a multi-task Lakeflow Job. It goes
inside the `tasks:` array of a Job resource YAML. The fragment by
itself is not deployable; drop it into a full Job under
`resources/jobs/<name>.yml` in a bundle, then deploy the bundle as in
2.2 above.

**Minimal wrapper to make a fragment deployable on its own:**

```yaml
# resources/jobs/my_job.yml
resources:
  jobs:
    my_job:
      name: my_job
      tasks:
        # paste the listing fragment here
        - task_key: ingest_salesforce_accounts
          notebook_task: ...
```

Then `databricks bundle deploy --target dev` and
`databricks bundle run my_job --target dev`.

**Chapters containing Lakeflow Job YAML fragments:** 33 (14).

### 2.4 GitHub Actions YAML (`.github/workflows/*.yml`)

**What it is.** A workflow that runs in GitHub Actions when triggered
by pushes, PRs, schedules, or manual dispatch. The workflow typically
calls `databricks bundle deploy` or the Databricks CLI against a
target workspace.

**How to use.**

```bash
# 1. Copy the listing into your repo
mkdir -p .github/workflows
cp databricks/v4/code/ch54/listing_54_13_deploy_workflow.yml \
   .github/workflows/deploy.yml

# 2. Set repo secrets (Settings > Secrets and variables > Actions)
#    DATABRICKS_HOST_DEV, DATABRICKS_TOKEN_DEV
#    DATABRICKS_HOST_STAGING, DATABRICKS_TOKEN_STAGING
#    DATABRICKS_HOST_PROD, DATABRICKS_TOKEN_PROD

# 3. Configure Environments (Settings > Environments) for any
#    job that uses `environment: staging` or `environment: prod`,
#    including manual-approval reviewers.

# 4. Commit and push. The workflow fires on the next push to main.
git add .github/workflows/deploy.yml
git commit -m "add deploy workflow"
git push
```

**Local testing.** `act` (the GitHub Actions local runner) can dry-run
a workflow without pushing:

```bash
brew install act
act -j deploy-dev -s DATABRICKS_HOST_DEV=$DATABRICKS_HOST \
                  -s DATABRICKS_TOKEN_DEV=$DATABRICKS_TOKEN
```

**Chapters containing GitHub Actions YAML:** 27 (1), 33 (1), 35 (4),
37 (1), 54 (1).

### 2.5 Terraform (`.tf`)

**What it is.** Infrastructure-as-code using the `databricks/databricks`
Terraform provider. Manages the same workspace objects as DAB (catalogs,
schemas, grants, jobs) plus cloud resources outside Databricks (Azure
resource groups, ADLS containers, Entra service principals).

**How to use.**

```bash
cd terraform/

# 1. Set Databricks + cloud creds
export DATABRICKS_HOST=...
export DATABRICKS_TOKEN=...
export ARM_SUBSCRIPTION_ID=...    # for Azure provider
export ARM_TENANT_ID=...
export ARM_CLIENT_ID=...
export ARM_CLIENT_SECRET=...

# 2. Initialize (downloads providers, sets up backend state)
terraform init

# 3. Preview the plan
terraform plan

# 4. Apply
terraform apply
```

**If the listing uses a remote state backend** (`backend "azurerm"` or
`backend "s3"`), the referenced resource group / bucket must exist
and be readable by the principal you authenticate as. Create it once
by hand, or via a separate bootstrap Terraform config.

**Chapters containing Terraform:** 34 (1).

### 2.6 LookML (`.lkml`)

**What it is.** Source code for a Looker model or view. Tells Looker
what table to read, what dimensions and measures to expose, and how
to join models together. Looker ingests it from a Git-backed LookML
project; it is not something you execute locally.

**How to use.**

1. Create a Looker project (Looker Admin > Projects > New Project),
   backed by a Git repository you control.
2. Clone the project locally. Copy the `.lkml` file to the
   appropriate path in the project (usually
   `models/<model>.model.lkml` for models, `views/<view>.view.lkml`
   for views).
3. Commit and push. Looker picks up the change from the LookML
   validator on the next "Deploy to Production" action in the
   Looker IDE.
4. Validate the LookML without pushing:

   ```bash
   looker lint models/<model>.model.lkml
   ```

**The Databricks connection the LookML references must already
exist** (Looker Admin > Connections). Chapter 39's file assumes a
connection pointing at your DBSQL warehouse.

**Chapters containing LookML:** 39 (1).

### 2.7 Bash scripts (`.sh`)

**What it is.** A shell script that calls `curl`, `databricks`, or
`gcloud`/`az` CLIs. Typically: obtain an OAuth token, fire a REST
call, or orchestrate a multi-step CLI flow.

**How to use.**

```bash
cd databricks/v3/code/ch33

# Make executable
chmod +x listing_33_27_step_1_get_oauth.sh

# The script reads from env vars; set them first. The top of the
# script lists what it needs.
export AZURE_TENANT_ID=...
export DATABRICKS_CLIENT_ID=...
export DATABRICKS_CLIENT_SECRET=...
export JOB_ID=...

# Run
./listing_33_27_step_1_get_oauth.sh
```

**If the script uses `jq`** (most OAuth examples do):
`brew install jq`.

**Chapters containing bash scripts:** 27 (2), 33 (6), 34 (12),
35 (3), 39 (3), 40 (1), 48 (1).

### 2.8 REST JSON payloads (`.json`)

**What it is.** A request body meant to be POSTed to a Databricks
REST API endpoint. The DEPLOY WITH line in the adjacent content
prose (or an ambient comment on the chapter's surrounding listings)
names the endpoint.

**How to use.**

```bash
# Example: fire a Jobs API run-now with the payload in listing_XX.json
curl -X POST \
  "${DATABRICKS_HOST}/api/2.1/jobs/run-now" \
  -H "Authorization: Bearer ${DATABRICKS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d @listing_XX.json
```

Common endpoints used across the chapters:

| Payload shape | POST to |
|---|---|
| `{"job_id": ..., "notebook_params": {...}}` | `/api/2.1/jobs/run-now` |
| `{"pipeline_id": ...}` | `/api/2.0/pipelines/<id>/updates` |
| `{"name": ..., "config": {"served_entities": [...]}}` | `/api/2.0/serving-endpoints` |
| `{"name": ..., "source": ...}` | `/api/2.0/vector-search/endpoints` |
| Databricks Apps config | `/api/2.0/apps` |
| `{"access_token": ..., "grant_type": "client_credentials"}` | `/oauth2/v2.0/token` (Entra, not Databricks) |

**Chapters containing REST JSON payloads:** 27 (1), 33 (1), 52 (1).

### 2.9 DBSQL SQL files (`.sql`)

**What it is.** A SQL statement (or a short series) meant to be run
against a Databricks SQL warehouse: CREATE / GRANT / SELECT / MERGE /
ai_query / Vector Search index creation / Monitor creation, and so on.

**How to use.** Three options.

**Option A: DBSQL editor (fastest).** Open the Databricks workspace,
click "SQL" in the sidebar, pick a warehouse, paste the file content,
click Run.

**Option B: `databricks sql` CLI.**

```bash
databricks sql query execute \
  --warehouse-id <your-warehouse-id> \
  --query "$(cat listing_26_05_merge_into_orders.sql)"
```

**Option C: The Statement Execution REST API** (for automation):

```bash
curl -X POST \
  "${DATABRICKS_HOST}/api/2.0/sql/statements" \
  -H "Authorization: Bearer ${DATABRICKS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{
    \"warehouse_id\": \"${WAREHOUSE_ID}\",
    \"statement\": $(cat listing_XX.sql | jq -Rs .)
  }"
```

**The warehouse must already exist.** Create one via
`databricks warehouses create` or the UI if you do not have one.

**Every chapter has at least a few SQL files.** The heaviest chapters
by SQL count: 36 (20), 30 (14), 29 (12), 28 (11), 38 (11), 37 (11),
26 (9), 42 (10), 33 (1 but very long MERGE).

### 2.10 Directory trees (`.txt`)

**What it is.** An ASCII directory layout with `├──`, `│`, `└──`
characters. It describes the expected file organization of a
repository or a project. It is **reference only**. There is no
"run" step.

**How to use.** Read it. Build your own repo to match the layout.

**Chapters containing directory trees:** 23 (1), 25 (1), 28 (1),
31 (1), 34 (1), 35 (5), 36 (5), 39 (5), 40 (1), 47 (1).

### 2.11 `pyproject.toml`

**What it is.** Python project metadata for a bundle or library.
Declares dependencies, tool configs (ruff, pytest), and entry
points.

**How to use.**

```bash
# Drop into the root of a Python project, then:
pip install -e .                  # dev install with current deps
# or
uv sync                           # if you use uv
```

**Chapters containing pyproject.toml:** 35 (1).

### 2.12 Properties files (`.properties`)

**What it is.** Key=value config for a service (Trino catalogs, Hive
metastore, Ranger, etc.). Not a Python or SQL artifact.

**How to use.** Copy the file into the service's config directory as
instructed by the chapter prose. For Trino, this is typically
`etc/catalog/<name>.properties`; restart the service to pick up
changes.

**Chapters containing properties files:** 28 (1, Trino catalog).

---

## 3. Chapter-by-chapter summary

Chapters with significant deploy-only content. Chapters not listed
are mostly Tier A/B Python that runs directly.

| Chapter | What is deploy-only | How to run it |
|---|---|---|
| v3/ch23 | 1 SQL + 1 dir tree | DBSQL editor + reference |
| v3/ch25 | 2 SQL + 1 dir tree | DBSQL editor + reference |
| v3/ch26 | 9 SQL | DBSQL editor (MERGE, time travel, generated columns) |
| v3/ch27 | 3 SQL, 2 bash, 1 JSON, 1 GHA, 1 DAB | Section 2.4 (GHA), 2.8 (JSON), 2.9 (SQL) |
| v3/ch28 | 11 SQL + 1 tree | DBSQL editor |
| v3/ch29 | 12 SQL | DBSQL editor (window functions, streaming) |
| v3/ch30 | 14 SQL | DBSQL editor (joins, aggregations, UDFs) |
| v3/ch31 | 4 SDP, 4 DAB, 3 SQL | Section 2.1 (SDP) + 2.2 (DAB) |
| v3/ch32 | 10 SDP, 4 DAB, 2 SQL | Section 2.1 + 2.2 |
| **v3/ch33** | 14 Lakeflow Job, 6 DAB, 6 bash, 1 SQL, 1 GHA, 1 JSON | **Highest deploy-weight chapter.** Section 2.2 + 2.3 + 2.7 + 2.8. Bundle the Job fragments as in 2.3. |
| v3/ch34 | 12 bash, 3 DAB, 1 TF | Section 2.2 + 2.5 + 2.7. TF uses remote state; see 2.5. |
| v3/ch35 | 5 tree, 4 GHA, 3 bash, 1 TOML, 1 DAB | Section 2.4 + 2.7 + 2.11 |
| v3/ch36 | 20 SQL | DBSQL editor (performance tuning queries) |
| v3/ch37 | 11 SQL, 1 GHA | DBSQL + Section 2.4 |
| v4/ch38 | 11 SQL | DBSQL editor (DBSQL warehouse setup) |
| v4/ch39 | 5 tree, 3 bash, 3 SQL, 1 LookML | Section 2.6 (LookML) + 2.7 |
| v4/ch40 | 2 SQL + 1 tree + 1 bash | DBSQL + 2.7 |
| v4/ch41 | 1 SQL | DBSQL editor |
| v4/ch42 | 10 SQL, 2 SDP | Section 2.1 + DBSQL for `ai_query` calls |
| v4/ch43 | 2 SQL | DBSQL editor (serving SQL calls) |
| v4/ch44 | 1 DAB, 1 SQL | Section 2.2 + DBSQL |
| v4/ch45 | 3 SQL | DBSQL editor (Vector Search admin SQL) |
| v4/ch46 | 3 SQL | DBSQL editor (MLflow admin) |
| v4/ch47 | 3 SQL, 1 SDP, 1 tree | Section 2.1 + DBSQL |
| v4/ch48 | 4 SQL, 1 DAB, 1 bash | Section 2.2 + 2.7 + DBSQL |
| v4/ch49 | 6 SQL, 2 DAB | Section 2.2 + DBSQL (Lakehouse Monitoring queries) |
| v4/ch50 | 1 DAB | Section 2.2 (Serverless GPU cluster policy) |
| v4/ch51 | 6 SQL, 1 SDP | Section 2.1 + DBSQL (Agent Bricks SQL) |
| v4/ch52 | 2 SQL, 1 JSON, 1 DAB | Section 2.2 + 2.8 + DBSQL |
| v4/ch53 | 2 SQL | DBSQL editor (Lakebase schema setup) |
| **v4/ch54** | 3 DAB, 2 SDP, 1 SQL, 1 GHA | Capstone bundle. See Section 2.1 + 2.2 + 2.4. |
| v4/ch55 | nothing; closer chapter has no code | n/a |

---

## 4. Cleanup: tearing down what Tier B creates

Tier B listings create persistent resources that keep billing until
explicitly deleted. Run these after you are done with a chapter.

### Serving endpoints (ch 43, 44, 48, 54)

```python
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()
w.serving_endpoints.delete(name="retail-recommender")
w.serving_endpoints.delete(name="retail-sentiment")
w.serving_endpoints.delete(name="retail-review-extractor")
```

### Vector Search indexes and endpoints (ch 45)

```python
from databricks.vector_search.client import VectorSearchClient
vsc = VectorSearchClient()
vsc.delete_index(index_name="main_prod.retail.policy_chunks_idx",
                 endpoint_name="retail-vs-endpoint")
vsc.delete_endpoint(name="retail-vs-endpoint")
```

### Lakehouse Monitors (ch 49, 54)

```python
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()
for t in ["retail.silver.orders_clean",
          "retail.gold.user_behavior_features",
          "retail.ml.recs_inference_log"]:
    try: w.quality_monitors.delete(table_name=t)
    except Exception: pass
```

### Lakebase instances (ch 53, 54)

```python
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()
w.database_instances.delete(name="retail-app-lakebase")
```

Lakebase instances have a minimum provisioned capacity; they keep
billing while they exist. Deleting is the only way to stop the
charge.

### SDP pipelines (ch 31, 32, 42, 47, 51, 54)

```bash
databricks pipelines stop --pipeline-id <id>
databricks pipelines delete --pipeline-id <id>
```

### Feature Store tables and MLflow models (ch 46, 47, 54)

Drop the backing Delta tables; the catalog references go away too.

```sql
DROP TABLE IF EXISTS main_prod.retail.user_features;
DROP TABLE IF EXISTS main_prod.retail.user_behavior_features;
DELETE FROM system.information_schema.models WHERE model_name = 'recommender_model';
```

Models registered in UC require `DELETE` on the model:

```python
from mlflow.tracking import MlflowClient
MlflowClient().delete_registered_model("main_prod.retail.recommender_model")
```

### Bundle teardown (covers most of the above)

If you deployed a chapter bundle, one command tears down every
resource it created:

```bash
databricks bundle destroy --target dev
```

This is the fastest cleanup for chapters that ship a bundle (ch 31,
32, 33, 34, 48, 49, 50, 52, 54).

---

## 5. Common errors and fixes

### `PERMISSION_DENIED: User does not have CREATE CATALOG`

Edit `_CHAPTER_CATALOGS` in the chapter's `_setup_chapter.py`. Point
at a catalog that already exists and that your principal has
`USE CATALOG` + `CREATE SCHEMA` on. Also adjust any hardcoded
catalog names inside the listing itself (most listings use
`main` or `main_prod`).

### `TABLE_OR_VIEW_NOT_FOUND: Table 'X.Y.Z' not found`

The `bootstrap()` call creates a stub table for unknown FQNs with a
generic `(id BIGINT, payload STRING, created_at TIMESTAMP)` schema.
If the listing expects specific columns on that table, the generic
schema does not match and queries fail.

Fix: open the chapter's `_setup_chapter.py`, find the helper for
that table type (orders / customers / products / reviews /
events / regions), and call it explicitly:

```python
# _setup_chapter.py bootstrap() end, inline fix
ensure_orders("X.Y.Z", n=200)
```

Or hand-write the `CREATE TABLE` for the specific schema the
listing expects and populate a few sample rows.

### `ENDPOINT_NOT_FOUND: retail-sentiment`

The listing calls an Agent Bricks or Model Serving endpoint that
does not exist in your workspace. Create it first (via UI: Machine
Learning > Serving > Create serving endpoint) or via the
adjacent listing that deploys it.

### `Feature Store table ... does not exist online`

`fe.publish_table(...)` has not run yet, or the Lakebase instance
named in the call does not exist. Create the Lakebase instance
first (ch 53 listings show how) then re-run the publish.

### `dlt` shim does something but nothing happens

If you are running an SDP file outside SDP, the `_runtime.dlt`
shim is a no-op; the decorators register nothing. This is expected.
To actually run an SDP file, follow Section 2.1.

### `Catalog name cannot contain hyphens`

Unity Catalog catalog names disallow `-`. Check the string; the
chapter might be showing a display-only name. Replace with `_`.

### `No authenticated user found` / `401 Unauthorized`

Your `DATABRICKS_HOST` or `DATABRICKS_TOKEN` env var is not set,
expired, or points at the wrong workspace. Regenerate the token
in the workspace UI under **User Settings > Developer > Access
Tokens**.

### `Could not find feature table main_prod.retail.user_features`

Feature table registration happens only if `fe.create_table(...)`
has been called. The listing wraps it in a `try/except` so the
first run creates it and subsequent runs skip; if the first run
failed for a permission reason, you end up with neither the
table nor the exception. Delete any partial state in UC and re-run.

---

## 6. Running the complete capstone (Ch 54) end-to-end

Chapter 54 is the capstone and the most comprehensive Tier C chapter.
If you want to see the whole retail intelligence platform stand up
from the extracted code, follow these steps:

```bash
# 0. Preflight (Section 0 of this runbook)

# 1. Build the bundle directory structure
mkdir retail-platform && cd retail-platform
cp <repo>/databricks/v4/code/ch54/listing_54_12_databricks.yml databricks.yml
mkdir -p resources/{pipelines,serving,apps,monitors,jobs,ml}
cp <repo>/databricks/v4/code/ch54/listing_54_05_endpoint.yml    resources/serving/recommender.yml
cp <repo>/databricks/v4/code/ch54/listing_54_09_app_bundle.yml  resources/apps/support.yml

# 2. Copy the SDP pipeline sources into the bundle's src/
mkdir src
cp <repo>/databricks/v4/code/ch54/listing_54_01_bronze_ingestion.py      src/bronze.py
cp <repo>/databricks/v4/code/ch54/listing_54_02_silver_gold_medallion.py src/medallion.py
cp <repo>/databricks/v4/code/ch54/listing_54_06_review_triage.py         src/review_triage.py

# Write the pipeline resource YAML by hand (references src/*.py):
cat > resources/pipelines/retail.yml <<'YAML'
resources:
  pipelines:
    retail_bronze:
      name: retail_bronze
      catalog: ${var.catalog}
      target: bronze
      libraries:
        - notebook: {path: ../../src/bronze.py}
        - notebook: {path: ../../src/medallion.py}
    retail_reviews:
      name: retail_reviews
      catalog: ${var.catalog}
      target: gold
      libraries:
        - notebook: {path: ../../src/review_triage.py}
YAML

# 3. Copy the Streamlit app for the Databricks App
mkdir app
cp <repo>/databricks/v4/code/ch54/listing_54_08_app.py  app/app.py
echo "streamlit\ndatabricks-sdk\npsycopg[binary]" > app/requirements.txt

# 4. Deploy
databricks bundle validate --target dev
databricks bundle deploy  --target dev

# 5. Run the non-pipeline listings once (idempotent)
python3 <repo>/databricks/v4/code/ch54/listing_54_03_feature_store.py
python3 <repo>/databricks/v4/code/ch54/listing_54_04_training_job.py
python3 <repo>/databricks/v4/code/ch54/listing_54_10_monitors.py

# 6. Apply the Lakebase grants from SQL
databricks sql query execute \
  --warehouse-id ${WAREHOUSE_ID} \
  --query "$(cat <repo>/databricks/v4/code/ch54/listing_54_07_lakebase_grants.sql)"

# 7. Later, teardown
databricks bundle destroy --target dev
```

That brings up every layer described in Chapter 54.
