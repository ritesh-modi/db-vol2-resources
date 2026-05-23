# Chapter 45 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 45.1 | `listing_45_01_step_1_ask_question.py` | python | Step 1: ask the question cold. No retrieval, no context. |
| 45.2 | `listing_45_02_generate_embedding_single_piece.py` | python | Generate an embedding for a single piece of text. |
| 45.3 | `listing_45_03_compute_cosine_similarity_between.py` | python | Compute cosine similarity between the query and each candidate chunk. |
| 45.4 | `listing_45_04_embed_several_sentences_print.py` | python | Embed several sentences and print the full pairwise distance matrix. |
| 45.5 | `listing_45_05_normalization_equivalent_forms_numpy.py` | python | Normalization. Two equivalent forms — numpy for offline code. |
| 45.6 | `listing_45_06_embed_spark_dataframe_text.py` | python | Embed a Spark DataFrame of text chunks in batches. |
| 45.7 | `listing_45_07_create_vector_search_endpoint.py` | python | Create the Vector Search endpoint. |
| 45.8 | `listing_45_08_source_table_uc_delta.py` | python | The source table: a UC Delta table of chunked policy text. |
| 45.9 | `listing_45_09_query_index_top_3.py` | python | Query the index. Top-3 nearest neighbors by cosine similarity. |
| 45.10 | `listing_45_10_filter_patterns_vector_search.py` | python | Filter patterns Vector Search supports. |
| 45.11 | `listing_45_11_read_index_health_freshness.py` | python | Read the index health, freshness, and row count. |
| 45.12 | `listing_45_12_create_direct_access_index.py` | python | Create a direct-access index, then upsert and delete rows by hand. |
| 45.13 | `listing_45_13_grant_retrieval_app_read.sql` | sql | Grant the retrieval app read access to the index. |
| 45.14 | `listing_45_14_fixed_size_chunking_overlap.py` | python | Fixed-size chunking with overlap. |
| 45.15 | `listing_45_15_recursive_character_splitter_try.py` | python | Recursive character splitter. |
| 45.16 | `listing_45_16_semantic_chunking_cut_where.py` | python | Semantic chunking. |
| 45.17 | `listing_45_17_target_schema_chunks_table.sql` | sql | The target schema for a chunks table that feeds a delta-sync index. |
| 45.18 | `listing_45_18_stage_1a_vector_search.py` | python | Stage 1a: vector search. |
| 45.19 | `listing_45_19_grounding_prompt_reusable_string.py` | python | The grounding prompt, as a reusable string constant. |
| 45.20 | `listing_45_20_end_end_rag_call.py` | python | The end-to-end RAG call. |
| 45.21 | `listing_45_21_refusal_aware_rag_short.py` | python | Refusal-aware RAG: short-circuit when retrieval is weak. |
| 45.22 | `listing_45_22_rendering_answer_clickable_citations.py` | python | Rendering the answer with clickable citations for a Databricks App. |
| 45.23 | `listing_45_23_validate_every_citation_well.py` | python | Validate every citation is well-formed and relevant. |
| 45.24 | `listing_45_24_target_schema_rag_eval.sql` | sql | The target schema for a RAG eval set. |
| 45.25 | `listing_45_25_compute_recall_k_mrr.py` | python | Compute recall@k and MRR over the full eval set. |
| 45.26 | `listing_45_26_llm_judge_faithfulness_relevance.py` | python | LLM-as-judge for faithfulness and relevance. |
| 45.27 | `listing_45_27_nightly_eval_job_run.py` | python | Nightly eval job. |
| 45.28 | `listing_45_28_defensive_layers_against_prompt.py` | python | Three defensive layers against prompt injection. |
| 45.29 | `listing_45_29_step_1a_ingest_policy.py` | python | Step 1a: ingest policy markdown from ADLS into UC. |
| 45.30 | `listing_45_30_step_2_apply_recursive.py` | python | Step 2: apply recursive chunking to every document. |
| 45.31 | `listing_45_31_step_3_delta_sync.py` | python | Step 3: delta-sync index on the chunks table. |
| 45.32 | `listing_45_32_step_4_serve_rag.py` | python | Step 4: serve the RAG pipeline behind a named endpoint. |
| 45.33 | `listing_45_33_step_5_storefront_chatbot.py` | python | Step 5: the storefront chatbot as a Databricks App (Streamlit). |

## Running the listings

### Prerequisites

```bash
set -a && source /Users/riteshmodi/books/new_spark/sparkbook/databricks/.env && set +a
source /Users/riteshmodi/books/new_spark/sparkbook/.venv/bin/activate
pip install "databricks-vectorsearch" "databricks-sdk" "databricks-connect==16.1.7"
```

### Vector Search endpoint + index

Listings 45.7 and 45.8 provision the endpoint and the delta-sync index.
Endpoint provisioning typically takes a few minutes; the first index
sync may take 10–20 minutes depending on workspace warmth.

```python
# 45.7 — create the endpoint (one-time per workspace)
from databricks.vector_search.client import VectorSearchClient
vsc = VectorSearchClient()
vsc.create_endpoint(name="retail-vs-endpoint", endpoint_type="STANDARD")
```

The embedding endpoint used throughout the chapter is
`databricks-gte-large-en` (the current default in 2026 default
workspaces). To list embedding endpoints available in your workspace:

```bash
databricks api get /api/2.0/serving-endpoints | jq '.endpoints[].name'
```

### Cleanup

```bash
databricks api delete /api/2.0/vector-search/indexes/<index_name>
databricks api delete /api/2.0/vector-search/endpoints/<endpoint_name>
```
