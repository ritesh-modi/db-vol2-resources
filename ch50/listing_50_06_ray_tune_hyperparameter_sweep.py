"""
Chapter 50, Listing 50.6 - A Ray Tune hyperparameter sweep.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: `tune.report(val_auc=val_auc)` (kwargs) is the deprecated Ray 1.x
shape; Ray 2.x requires a single positional dict:
`tune.report({"val_auc": val_auc})`. The kwargs form raises
`TypeError: report() got an unexpected keyword argument 'val_auc'`.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# A Ray Tune hyperparameter sweep on the retail classifier.
# 64 concurrent trials; ASHA early stopping; best config at the end.
import torch
from ray import tune
from ray.tune.schedulers import ASHAScheduler

# Placeholders the reader supplies for their workload.
def build_classifier(hidden_size, num_layers, dropout): raise NotImplementedError
def train_one_epoch(model, optimizer): raise NotImplementedError
def evaluate(model, val_loader):       raise NotImplementedError
val_loader = None

def trainable(config):
    # config is a dict of hyperparameters Tune is searching over.
    model = build_classifier(
        hidden_size=config["hidden_size"],
        num_layers=config["num_layers"],
        dropout=config["dropout"],
    )
    optimizer = torch.optim.AdamW(model.parameters(), lr=config["lr"])

    for step in range(30):                     # up to 30 epochs
        train_one_epoch(model, optimizer)
        val_auc = evaluate(model, val_loader)
        tune.report({"val_auc": val_auc})      # Ray 2.x: positional dict

search_space = {
    "lr":          tune.loguniform(1e-5, 1e-3),
    "hidden_size": tune.choice([256, 512, 1024]),
    "num_layers":  tune.choice([2, 4, 6, 8]),
    "dropout":     tune.uniform(0.0, 0.5),
}

tuner = tune.Tuner(
    trainable,
    param_space=search_space,
    tune_config=tune.TuneConfig(
        num_samples=64,
        scheduler=ASHAScheduler(
            metric="val_auc", mode="max",
            max_t=30, grace_period=3, reduction_factor=3,
        ),
    ),
)

results = tuner.fit()
print(results.get_best_result(metric="val_auc", mode="max").config)
