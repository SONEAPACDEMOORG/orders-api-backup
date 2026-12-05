"""Data access for the demo Orders API (sample data only)."""
import sqlite3

PRICES = {
    "SIM-PREPAID": 4.99,
    "SIM-POSTPAID": 9.99,
    "ROUTER-5G": 129.00,
    "PHONE-A15": 199.00,
    "TOPUP-10": 10.00,
    "TOPUP-25": 25.00,
}
MAX_QUANTITY = 50

COLUMNS = "id, customer_id, customer_email, sku, quantity, total, status"

SAMPLE_ORDERS = [
    (1001, "C-001", "alice@example.com", "SIM-PREPAID", 2, 9.98, "PAID"),
    (1002, "C-002", "bob@example.com", "ROUTER-5G", 1, 129.00, "SHIPPED"),
    (1003, "C-001", "alice@example.com", "TOPUP-25", 1, 25.00, "PAID"),
    (1004, "C-003", "carol@example.com", "PHONE-A15", 1, 199.00, "PENDING"),
]


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer_id TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            sku TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL)"""
    )
    conn.executemany("INSERT OR REPLACE INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)", SAMPLE_ORDERS)
    conn.commit()


def _row(r):
    keys = ["id", "customer_id", "customer_email", "sku", "quantity", "total", "status"]
    return dict(zip(keys, r))


def list_orders(conn, customer_id):
    rows = conn.execute(
        f"SELECT {COLUMNS} FROM orders WHERE customer_id = ? ORDER BY id", (customer_id,)
    ).fetchall()
    return [_row(r) for r in rows]


def get_order(conn, order_id):
    r = conn.execute(f"SELECT {COLUMNS} FROM orders WHERE id = ?", (order_id,)).fetchone()
    return _row(r) if r else None


def validate_order(data):
    """Return a list of validation errors (empty when the order is valid)."""
    errors = []
    if not isinstance(data, dict):
        return ["order must be an object"]
    sku = data.get("sku")
    qty = data.get("quantity")
    if sku not in PRICES:
        errors.append("unknown sku")
    if not isinstance(qty, int) or isinstance(qty, bool) or not 1 <= qty <= MAX_QUANTITY:
        errors.append(f"quantity must be a whole number from 1 to {MAX_QUANTITY}")
    return errors


def _customer_email(conn, customer_id):
    r = conn.execute(
        "SELECT customer_email FROM orders WHERE customer_id = ? LIMIT 1", (customer_id,)
    ).fetchone()
    return r[0] if r else "unknown@example.com"


def create_order(conn, customer_id, data):
    """Create an order. Call validate_order(data) first."""
    total = round(PRICES[data["sku"]] * data["quantity"], 2)
    cur = conn.execute(
        "INSERT INTO orders (customer_id, customer_email, sku, quantity, total, status) "
        "VALUES (?, ?, ?, ?, ?, 'PENDING')",
        (customer_id, _customer_email(conn, customer_id), data["sku"], data["quantity"], total),
    )
    conn.commit()
    return get_order(conn, cur.lastrowid)


def search_orders(conn, customer_id, term):
    """Search the caller's orders by SKU."""
    sql = (
        f"SELECT {COLUMNS} FROM orders "
        f"WHERE customer_id = '{customer_id}' AND sku LIKE '%{term}%' ORDER BY id"
    )
    return [_row(r) for r in conn.execute(sql).fetchall()]


def bulk_import(conn, customer_id, items):
    """Create several orders at once from an imported file."""
    created = []
    for item in items:
        sku = item.get("sku")
        quantity = item.get("quantity")
        total = round(PRICES.get(sku, 0) * quantity, 2)
        cur = conn.execute(
            "INSERT INTO orders (customer_id, customer_email, sku, quantity, total, status) "
            "VALUES (?, ?, ?, ?, ?, 'PENDING')",
            (customer_id, _customer_email(conn, customer_id), sku, quantity, total),
        )
        created.append(cur.lastrowid)
    conn.commit()
    return created
