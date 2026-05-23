# Chapter 44 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 44.1 | `listing_44_01_same_code_path_different.py` | python | Same code path, three different models. Only the endpoint name changes. |
| 44.2 | `listing_44_02_estimate_cost_before_committing.py` | python | Estimate cost before committing to a workload. Replace the rate |
| 44.3 | `listing_44_03_temperatures_same_prompt_run.py` | python | Three temperatures on the same prompt. Run each twice to see the |
| 44.4 | `listing_44_04_max_tokens_plus_stop.py` | python | max_tokens plus stop sequences to get a clean, bounded response. |
| 44.5 | `listing_44_05_structured_json_output_schema.py` | python | Structured JSON output: schema-enforced, parseable without try/except. |
| 44.6 | `listing_44_06_streaming_consume_server_sent.py` | python | Streaming: consume the server-sent events as they arrive. |
| 44.7 | `listing_44_07_log_probabilities_convert_confidence.py` | python | Log probabilities: convert to confidence and route accordingly. |
| 44.8 | `listing_44_08_four_presets_pick_task.py` | python | Four presets. Pick one by task; do not hand-tune per call. |
| 44.9 | `listing_44_09_calling_reasoning_endpoint_gpt.py` | python | Calling a reasoning endpoint: GPT-5.4 reasoning variant. |
| 44.10 | `listing_44_10_calling_claude_extended_thinking.py` | python | Calling Claude with extended thinking enabled. |
| 44.11 | `listing_44_11_same_prompt_models_reasoning.py` | python | Same prompt, three models. The reasoning model is the only one |
| 44.12 | `listing_44_12_create_external_model_endpoint.py` | python | Create an External Model endpoint that proxies to OpenAI's GPT-5.4 mini. |
| 44.13 | `listing_44_13_primary_gemini_3_1.py` | python | Primary: Gemini 3.1 Flash Lite. Fallback: Claude Sonnet 4.6. |
| 44.14 | `listing_44_14_confidence_based_fallback_caller.py` | python | Confidence-based fallback in the caller: the 1% of low-confidence |
| 44.15 | `listing_44_15_run_eval_set_through.py` | python | Run the eval set through three candidate models, store results as a |
| 44.16 | `listing_44_16_before_swap_retail_summarizer.yml` | yaml | Before the swap: retail-summarizer pointed at Claude Sonnet. |
| 44.17 | `listing_44_17_confirm_swap_took_effect.sql` | sql | Confirm the swap took effect: the inference table's model_name |

`_runtime.py` provides local fallbacks for `spark` and `dlt` so Python
listings import cleanly outside Databricks.
