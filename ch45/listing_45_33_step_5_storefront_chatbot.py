"""
Chapter 45, Listing 45.33 - Step 5: the storefront chatbot as a Databricks App (Streamlit).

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

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Step 5: the storefront chatbot as a Databricks App (Streamlit).
# Deployed from a bundle; authenticated through the app's service
# principal; calls the 'retail-rag' endpoint on every user question.

import streamlit as st
from databricks.sdk import WorkspaceClient

st.title("Contoso Retail Help")
w = WorkspaceClient()
question = st.chat_input("Ask about returns, shipping, warranty, or a product.")

if question:
    with st.spinner("Looking it up..."):
        resp = w.serving_endpoints.query(
            name="retail-rag",
            dataframe_records=[{"question": question}],
        )
        r = resp.predictions[0]

    if r["refusal"]:
        st.info(r["answer"])
    else:
        st.markdown(render_answer_html(r), unsafe_allow_html=True)

    with st.expander("Sources"):
        for c in r["citations"]:
            st.markdown(
                f"- **[{c['index']}]** {c['source_doc']} "
                f"([open]({c.get('source_uri', '#')}))"
            )
