"""
Chapter 54, Listing 54.8 - Retail support console Streamlit app (app.py).

Packaged as a Databricks App. Deploy via the app bundle resource in
listing 54.9; the runtime launches this with
`streamlit run app.py --server.port 8080` inside the App's container.

Authentication model:
  - The App's service principal holds the minimum UC permissions it
    needs (sql, serving.serving-endpoints, database).
  - Per-user identity is layered on top: `st.context.user.email` is
    the logged-in UC principal, used both as a filter for queries and
    as a key for Lakebase session reads.

Dependencies (declare in requirements.txt next to app.py):
  streamlit
  databricks-sdk
  psycopg[binary]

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


import streamlit as st
from databricks.sdk import WorkspaceClient
import psycopg

st.set_page_config(page_title="Contoso Retail Support", layout="wide")
w = WorkspaceClient()

# The current user is already authenticated by the App runtime.
USER = st.context.user.email

col_chat, col_state = st.columns([3, 2])

# -------- Left: chat with the Supervisor --------
with col_chat:
    st.header("Customer support assistant")
    if "messages" not in st.session_state:
        st.session_state["messages"] = []
    for msg in st.session_state["messages"]:
        st.chat_message(msg["role"]).markdown(msg["content"])

    user_turn = st.chat_input("How can I help?")
    if user_turn:
        st.session_state["messages"].append(
            {"role": "user", "content": user_turn}
        )
        resp = w.serving_endpoints.query(
            name="retail-support-assistant",
            dataframe_records=[{
                "question": user_turn,
                "user_id":  USER,
                "history":  st.session_state["messages"],
            }],
        )
        answer = resp.predictions[0]["answer"]
        st.session_state["messages"].append(
            {"role": "assistant", "content": answer}
        )
        st.chat_message("assistant").markdown(answer)

# -------- Right: session state + recent orders --------
with col_state:
    st.header("This customer right now")

    # Pull session state live from a Databricks-managed online store
    # ("Lakebase"). Real SDK shape: there is no `w.database.get_connection`
    # — that method does not exist on the `database` API in databricks-sdk
    # 0.110.0. The real pattern is two-step:
    #   1) discover the instance's host via `get_database_instance`
    #   2) generate a short-lived OAuth token via `generate_database_credential`
    #   3) connect with plain psycopg using that token as the password
    inst = w.database.get_database_instance(name="retail-app-lakebase")
    cred = w.database.generate_database_credential(
        instance_names=["retail-app-lakebase"],
    )
    dsn = (
        f"host={inst.read_write_dns} port=5432 dbname=retail_app "
        f"user={USER} password={cred.token} sslmode=require"
    )
    with psycopg.connect(dsn) as pg:
        with pg.cursor() as cur:
            cur.execute(
                "SELECT cart_id, items, total_amount, updated_at "
                "FROM retail_app.carts WHERE user_id = %s "
                "ORDER BY updated_at DESC LIMIT 1",
                (USER,),
            )
            cart = cur.fetchone()
    if cart:
        cid, items, total, updated = cart
        st.subheader("Current cart")
        st.json(items)
        st.caption(f"Total: {total}  updated {updated}")

    # Recent orders via DBSQL (UC permissions enforced automatically).
    # Real SDK shape: `w.sql` does not exist on WorkspaceClient. The real
    # path for synchronous DBSQL execution is `w.statement_execution.
    # execute_statement(statement=..., warehouse_id=..., wait_timeout=...)`.
    # Also: never interpolate `USER` into the SQL string — use a parameterized
    # statement to avoid injection.
    st.subheader("Recent orders")
    from databricks.sdk.service.sql import (
        StatementParameterListItem, StatementState,
    )
    import time
    stmt = w.statement_execution.execute_statement(
        warehouse_id  = st.secrets["warehouse_id"],
        statement     = (
            "SELECT order_id, order_ts, total_amount_inr, status "
            "FROM main_prod.retail.orders "
            "WHERE user_id = :user_id "
            "ORDER BY order_ts DESC LIMIT 10"
        ),
        parameters    = [StatementParameterListItem(name="user_id", value=USER)],
        wait_timeout  = "30s",
    )
    while stmt.status.state in (StatementState.RUNNING, StatementState.PENDING):
        time.sleep(1)
        stmt = w.statement_execution.get_statement(stmt.statement_id)
    if stmt.result and stmt.result.data_array:
        st.dataframe(stmt.result.data_array)

# Streamlit auto-refreshes on user action; for real-time escalations
# add a lightweight st.empty() polling loop.
