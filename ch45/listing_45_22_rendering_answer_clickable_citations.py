"""
Chapter 45, Listing 45.22 - Rendering the answer with clickable citations for a Databricks App.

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


# Rendering the answer with clickable citations for a Databricks App.
import re, json

def render_answer_html(result: dict) -> str:
    # Map index -> (source_doc, source_uri) for rendering.
    chunks = result["chunks"]
    id_to_source = {
        i + 1: (c.get("source_doc", "source"), c.get("source_uri", "#"),
                c.get("heading_path", ""))
        for i, c in enumerate(chunks)
    }

    def replace_marker(m):
        idx = int(m.group(1))
        src = id_to_source.get(idx)
        if not src:
            return m.group(0)   # leave unknown markers alone
        doc_name, uri, heading = src
        label = f"{doc_name}"
        if heading:
            label += f" &#x2192; {heading}"
        return (f'<a href="{uri}" class="citation" '
                f'title="{label}">[{idx}]</a>')

    html_answer = re.sub(r"\[(\d+)\]", replace_marker, result["answer"])
    return html_answer

# Example:
# In: "Electronics returns are accepted within 14 days [1], and opened
#      packaging is final sale [1][2]."
# Out: "Electronics returns are accepted within 14 days
#       <a href='...'>[1]</a>, and opened packaging is final sale
#       <a href='...'>[1]</a><a href='...'>[2]</a>."
