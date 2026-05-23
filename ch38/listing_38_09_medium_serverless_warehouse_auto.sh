#!/usr/bin/env bash
# DEPLOY WITH: run in a shell with the Databricks CLI installed and authenticated.
#
# Chapter 38, Listing 38.9 - Medium serverless warehouse with auto-scale for morning burst.

# Medium serverless warehouse with auto-scale for morning burst.
databricks warehouses create --json '{
  "name":                      "retail_exec_bi",
  "cluster_size":              "Medium",
  "warehouse_type":            "PRO",
  "enable_serverless_compute": true,
  "auto_stop_mins":            15,
  "min_num_clusters":          1,
  "max_num_clusters":          3,
  "enable_photon":             true,
  "tags": {"custom_tags": [
    {"key": "team",    "value": "retail-mlops"},
    {"key": "purpose", "value": "exec-dashboard"}
  ]}
}'
