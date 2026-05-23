"""
Chapter 53, Listing 53.8 - Databricks App code: add a product to the cart with optimistic concurrency.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: connection opens via
`w.database.generate_database_credential(...)` instead of the fictional
`w.database.get_connection()`.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# The Databricks App's code for adding a product to the cart.
# Uses optimistic concurrency via the version column.
import json, uuid
from decimal import Decimal
import psycopg
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

INSTANCE_NAME = "retail-app-lakebase"
DATABASE_NAME = "retail_app"


def _open_conn():
    instance = w.database.get_database_instance(name=INSTANCE_NAME)
    cred     = w.database.generate_database_credential(
        instance_names=[INSTANCE_NAME],
        request_id=str(uuid.uuid4()),
    )
    me = w.current_user.me()
    return psycopg.connect(
        host=instance.read_write_dns, port=5432, dbname=DATABASE_NAME,
        user=me.user_name, password=cred.token,
        sslmode="require", autocommit=False,
    )


def add_to_cart(session_id: str, product_id: str, qty: int, price: float):
    with _open_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT cart_id, items, total_amount, version "
                "FROM retail_app.carts WHERE session_id = %s",
                (session_id,),
            )
            row = cur.fetchone()
            if row is None:
                # First item: create the cart.
                cart_id = str(uuid.uuid4())
                cur.execute(
                    "INSERT INTO retail_app.carts "
                    "(cart_id, session_id, items, total_amount) "
                    "VALUES (%s, %s, %s::jsonb, %s)",
                    (cart_id, session_id,
                     json.dumps([{"sku": product_id, "qty": qty, "price": price}]),
                     qty * price),
                )
            else:
                cart_id, items, total, version = row
                new_items = items + [{"sku": product_id, "qty": qty, "price": price}]
                # total is Decimal (Postgres NUMERIC(12,2)); convert the
                # float addend to Decimal before adding, or Python raises
                # TypeError: unsupported operand type(s) for +: 'Decimal' and 'float'.
                new_total = total + Decimal(str(qty * price))
                cur.execute(
                    "UPDATE retail_app.carts SET "
                    "items = %s::jsonb, total_amount = %s, "
                    "version = version + 1, updated_at = now() "
                    "WHERE cart_id = %s AND version = %s",
                    (json.dumps(new_items), new_total,
                     cart_id, version),
                )
                if cur.rowcount == 0:
                    raise RuntimeError("cart was modified concurrently; retry")
        conn.commit()
