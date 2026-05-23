#!/usr/bin/env bash
# DEPLOY WITH: run in a shell with the Databricks CLI installed and authenticated
#              (`databricks auth login --host <workspace-url>` or DATABRICKS_HOST + DATABRICKS_TOKEN env).
#
# Chapter 38, Listing 38.1 - Create a warehouse with the right auto-stop settings.

# Create a warehouse with the right auto-stop settings.
databricks warehouses create --json '{
  "name":                      "retail_bi",
  "cluster_size":              "Medium",
  "warehouse_type":            "PRO",
  "enable_serverless_compute": true,
  "auto_stop_mins":            10,
  "min_num_clusters":          1,
  "max_num_clusters":          1,
  "tags": {"custom_tags": [
    {"key": "team",    "value": "retail-analytics"},
    {"key": "purpose", "value": "bi-routine"}
  ]}
}'
