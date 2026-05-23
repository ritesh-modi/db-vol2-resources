# Chapter 41 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 41.1 | `listing_41_01_create_genie_space_sdk.py` | python | Create a Genie space via the SDK (same thing the UI does underneath). |
| 41.2 | `listing_41_02_five_minute_grounding_upgrade.sql` | sql | The five-minute grounding upgrade: comment every important column. |
| 41.3 | `listing_41_03_attach_certified_metrics_space.py` | python | Attach certified metrics to the space, through the SDK. |
| 41.4 | `listing_41_04_add_knowledge_entries_sdk.py` | python | Add knowledge entries via the SDK. The UI version is identical. |
| 41.5 | `listing_41_05_pre_seed_space_thirty.py` | python | Pre-seed a space with thirty approved sample questions via the SDK. |
| 41.6 | `listing_41_06_publish_workspace_skill_retail.py` | python | Publish a workspace skill for the retail segmentation explainer. |
| 41.7 | `listing_41_07_eval_set_uc_table.py` | python | The eval set is a UC table with three columns: |
| 41.8 | `listing_41_08_snippet.py` | python | extracted listing |
| 41.9 | `listing_41_09_snippet.py` | python | extracted listing |

`_runtime.py` provides local fallbacks for `spark` and `dlt` so Python
listings import cleanly outside Databricks.
