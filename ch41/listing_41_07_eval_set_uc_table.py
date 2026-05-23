"""
Chapter 41, Listing 41.7 - Evaluate a Genie space against a UC eval table.

Extracted from the chapter generator script.

NOTE on the real Databricks SDK (verified against databricks-sdk 0.110.0):

  * There is NO `w.sql.query(...)` method. Use the Statement Execution API:
    `w.statement_execution.execute_statement(statement=..., warehouse_id=...)`.

  * There is NO `w.genie.ask(...)` method. The real flow is:
        result = w.genie.start_conversation_and_wait(space_id=..., content=question)
        # result has .attachments — for query-attachment(s):
        qr = w.genie.get_message_query_result_by_attachment(
                 space_id=..., conversation_id=result.conversation_id,
                 message_id=result.id, attachment_id=att.attachment_id)

The eval set is still a UC table with three columns:
    question       STRING
    expected_sql   STRING
    expected_rows  STRING (serialised JSON; compared by structure + values)
"""

from _setup_chapter import bootstrap
bootstrap()


import datetime, json, time, mlflow, pandas as pd
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import StatementState

w           = WorkspaceClient()
SPACE_ID    = "01f2b3c4-5d6e-7f89-a012-3b4c5d6e7f89"   # your Genie space
WAREHOUSE_ID= "abc123def456"                            # warehouse to run SQL against


def run_sql(stmt: str):
    """Statement Execution API wrapper."""
    r = w.statement_execution.execute_statement(
        statement=stmt, warehouse_id=WAREHOUSE_ID, wait_timeout="50s")
    while r.status.state in (StatementState.RUNNING, StatementState.PENDING):
        time.sleep(2)
        r = w.statement_execution.get_statement(r.statement_id)
    return r

# 1) Read the eval set as a pandas DataFrame.
res = run_sql("SELECT question, expected_sql, expected_rows "
              "FROM main_prod.genie_evals.retail_eval_set")
eval_rows = res.result.data_array or []
eval_df   = pd.DataFrame(eval_rows, columns=["question", "expected_sql", "expected_rows"])


def ask_genie(question: str) -> dict:
    """Real Genie API: open conversation, wait for answer, fetch the
    agent-generated SQL and the rows it produced."""
    msg = w.genie.start_conversation_and_wait(
        space_id=SPACE_ID, content=question,
        timeout=datetime.timedelta(seconds=180),
    )
    generated_sql, rows = None, None
    for att in (msg.attachments or []):
        if hasattr(att, "query") and att.query and att.query.query:
            generated_sql = att.query.query
            qr = w.genie.get_message_query_result_by_attachment(
                space_id=SPACE_ID, conversation_id=msg.conversation_id,
                message_id=msg.id, attachment_id=att.attachment_id,
            )
            sr = qr.statement_response
            if sr and sr.result and sr.result.data_array:
                rows = sr.result.data_array
            break
    return {"generated_sql": generated_sql or "", "rows": rows or []}


# 2) Score every question.
with mlflow.start_run(run_name="retail-genie-eval"):
    results = []
    for _, row in eval_df.iterrows():
        actual = ask_genie(row.question)
        matches_sql  = (actual["generated_sql"].strip() == row.expected_sql.strip())
        matches_rows = (json.loads(row.expected_rows) == actual["rows"])
        results.append({
            "question":   row.question,
            "sql_match":  matches_sql,
            "rows_match": matches_rows,
        })
    results_df = pd.DataFrame(results)
    mlflow.log_metric("sql_accuracy", results_df["sql_match"].mean())
    mlflow.log_metric("row_accuracy", results_df["rows_match"].mean())
    mlflow.log_table(results_df, "eval_details.json")
