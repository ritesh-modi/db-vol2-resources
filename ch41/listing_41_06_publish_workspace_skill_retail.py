"""
Chapter 41, Listing 41.6 - Publish a workspace-wide skill (retail segmentation explainer).

Extracted from the chapter generator script.

NOTE on the real Databricks SDK (verified against databricks-sdk 0.110.0):
there is NO `w.genie.publish_workspace_skill(...)` method. "Workspace
skills" are a Mosaic AI Agent concept — they're registered with Unity
Catalog as UDF/UC FUNCTION (or as Serving endpoint tools) and surfaced to
agents through the Agent Bricks / playgrounds runtime, not through the
Genie Spaces API.

Two practical ways to expose a reusable retail-segmentation tool to the
agent on the current SDK:

  A) Register a SQL function in UC, then add the function to a Genie space's
     `data_sources` (Genie can call UC functions as part of its reasoning).

  B) Build a Mosaic AI agent that wraps the segmentation logic and expose
     it as a `w.serving_endpoints.create(...)` endpoint; the workspace-wide
     "skill" surface in Agent Bricks consumes that endpoint.

Option A is the path that stays closest to the chapter's pedagogical intent.
"""

from _setup_chapter import bootstrap
bootstrap()


# Option A: register the segmentation explainer as a UC FUNCTION.
# Add this function to a Genie space's data_sources to make it callable from
# the agent's reasoning.

DDL = """
CREATE OR REPLACE FUNCTION main_prod.retail.retail_segmentation_explainer(
    customer_id_in STRING
)
RETURNS TABLE (
    customer_id        STRING,
    segment_label      STRING,
    segment_definition STRING
)
COMMENT 'Explains the retail team''s five-segment customer classification.
Use when users ask about retail segments, customer segmentation, or which
segment a specific customer is in.'
RETURN
    SELECT c.customer_id, c.segment_label, c.segment_definition
    FROM   main_prod.retail.dim_customer_segmentation c
    WHERE  (customer_id_in IS NULL OR c.customer_id = customer_id_in)
    ORDER BY c.segment_label;
"""

# To make it callable from Genie:
#   1. Run the DDL above via spark.sql / DBSQL warehouse.
#   2. Add an entry to `data_sources.tables` (or to a `data_sources.functions`
#      list if the export format supports it for your workspace) of the
#      space's serialized export, then call w.genie.update_space(...).
#   3. The agent will surface the function as a callable tool when the user
#      asks segmentation questions.
