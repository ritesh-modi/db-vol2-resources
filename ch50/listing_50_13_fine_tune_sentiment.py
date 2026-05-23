"""
Chapter 50, Listing 50.13 - fine_tune_sentiment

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

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# fine_tune_sentiment.py
# Runs on a single H100 via Serverless GPU. MLflow captures the run;
# the trained model is registered to UC at the end.

import torch, mlflow
from transformers import (
    AutoTokenizer, AutoModelForSequenceClassification,
    TrainingArguments, Trainer,
)
from datasets import Dataset

BASE_MODEL   = "meta-llama/Llama-3.2-3B"
OUTPUT_MODEL = "main_prod.retail.sentiment_llm"

mlflow.set_registry_uri("databricks-uc")
mlflow.set_experiment("/Shared/retail_experiments/sentiment_llm")

# 1) Data from a UC table.
reviews = (spark.table("main_prod.retail.review_corpus_labeled")
    .toPandas())
ds = Dataset.from_pandas(reviews)

# 2) Tokenize.
tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
def tokenize(row):
    out = tokenizer(row["review_text"], truncation=True, max_length=512,
                    padding="max_length")
    out["labels"] = row["sentiment_id"]
    return out
ds = ds.map(tokenize, batched=False)
ds = ds.train_test_split(test_size=0.1, seed=42)

# 3) Model.
model = AutoModelForSequenceClassification.from_pretrained(
    BASE_MODEL, num_labels=3, torch_dtype=torch.bfloat16,
)
model.config.pad_token_id = tokenizer.pad_token_id

# 4) Trainer (bf16, gradient checkpointing, Flash attention if available).
args = TrainingArguments(
    output_dir="/tmp/sentiment_llm",
    num_train_epochs=3,
    per_device_train_batch_size=16,
    gradient_accumulation_steps=2,           # effective batch 32
    bf16=True,
    gradient_checkpointing=True,
    learning_rate=3e-5,
    warmup_steps=200,
    save_steps=500,
    save_total_limit=3,                      # keep last 3 checkpoints
    logging_steps=50,
    evaluation_strategy="steps",
    eval_steps=500,
    report_to="mlflow",                       # autolog hooks into MLflow
    run_name="fine_tune_2026_04_24",
)

trainer = Trainer(
    model=model, args=args,
    train_dataset=ds["train"], eval_dataset=ds["test"],
    tokenizer=tokenizer,
)

with mlflow.start_run(run_name="fine_tune_2026_04_24"):
    trainer.train()

    # 5) Evaluate; log final metrics.
    metrics = trainer.evaluate()
    mlflow.log_metrics(metrics)

    # 6) Register to UC.
    mlflow.transformers.log_model(
        transformers_model={"model": trainer.model,
                             "tokenizer": tokenizer},
        artifact_path="model",
        registered_model_name=OUTPUT_MODEL,
        task="text-classification",
    )
