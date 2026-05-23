"""
Chapter 53, Listing 53.6 - A checkout transaction.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: opens the Lakebase connection via
`w.database.generate_database_credential(...)` (not the fictional
`w.database.get_connection()`). The transaction itself is plain
Postgres — Lakebase supports `BEGIN/COMMIT/ROLLBACK` and `FOR UPDATE`
row locks identically.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# A checkout transaction: four writes that must all succeed or all fail.
# Standard Postgres; Lakebase supports it identically.
import uuid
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


def charge_payment(user_id, payment_method_id, amount) -> str:
    """Placeholder for the real payment-processor MCP tool / internal API call."""
    raise NotImplementedError


def checkout(user_id: str, cart_id: str, payment_method_id: str) -> str:
    with _open_conn() as conn:
        with conn.cursor() as cur:
            # 1. Lock the cart row for update; other checkouts wait.
            cur.execute(
                "SELECT items, total_amount FROM carts "
                "WHERE cart_id = %s FOR UPDATE",
                (cart_id,),
            )
            cart_row = cur.fetchone()
            if not cart_row:
                raise ValueError("cart not found")
            items, total = cart_row

            # 2. Decrement inventory. CASE WHEN catches stock-out.
            for sku, qty in items:
                cur.execute(
                    "UPDATE inventory SET quantity = quantity - %s "
                    "WHERE sku = %s AND quantity >= %s",
                    (qty, sku, qty),
                )
                if cur.rowcount != 1:
                    raise RuntimeError(f"stock out on {sku}")

            # 3. Create the order.
            cur.execute(
                "INSERT INTO orders (user_id, total, status, created_at) "
                "VALUES (%s, %s, 'pending_payment', now()) RETURNING order_id",
                (user_id, total),
            )
            order_id = cur.fetchone()[0]

            # 4. Charge the payment method via an MCP tool or internal call.
            charge_id = charge_payment(user_id, payment_method_id, total)
            cur.execute(
                "UPDATE orders SET status = 'paid', charge_id = %s "
                "WHERE order_id = %s",
                (charge_id, order_id),
            )

            # 5. Clear the cart.
            cur.execute("DELETE FROM carts WHERE cart_id = %s", (cart_id,))

        # Commit or roll back as one.
        conn.commit()
    return order_id
