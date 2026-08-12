# support_db.py — SQLite store for support-agent orders and FAQ articles

from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "support.db"

_SEED_ORDERS = [
    ("ORD-1001", "Shipped", "UPS", "1Z999AA10123456784", "2026-08-14"),
    ("ORD-1002", "Processing", None, None, "2026-08-16"),
    ("ORD-1003", "Delivered", "FedEx", "794612345678", "2026-08-10"),
    ("ORD-1004", "Cancelled", None, None, None),
]

_SEED_FAQ = [
    (
        "Shipping & delivery",
        "shipping,delivery,ship,eta,track",
        (
            "Standard shipping takes 3–5 business days. Express is 1–2 business days. "
            "You can track an order with your order ID (e.g. ORD-1001)."
        ),
    ),
    (
        "Returns & refunds",
        "return,refund,exchange",
        (
            "Returns are accepted within 30 days of delivery for unused items in original packaging. "
            "Refunds are issued to the original payment method within 5–7 business days after we receive the return."
        ),
    ),
    (
        "Billing & payments",
        "billing,charge,payment,invoice,card",
        (
            "We accept major credit cards and PayPal. You will see a charge from Agent One Support. "
            "For billing disputes, provide your order ID and we will investigate."
        ),
    ),
    (
        "Account help",
        "account,password,login,email",
        (
            "Reset your password from the sign-in page using \"Forgot password\". "
            "If you cannot access your email, contact a human agent for identity verification."
        ),
    ),
]


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                carrier TEXT,
                tracking TEXT,
                eta TEXT
            );

            CREATE TABLE IF NOT EXISTS faq (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                keywords TEXT NOT NULL,
                answer TEXT NOT NULL
            );
            """
        )
        if conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0:
            conn.executemany(
                """
                INSERT INTO orders (order_id, status, carrier, tracking, eta)
                VALUES (?, ?, ?, ?, ?)
                """,
                _SEED_ORDERS,
            )
        if conn.execute("SELECT COUNT(*) FROM faq").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO faq (title, keywords, answer) VALUES (?, ?, ?)",
                _SEED_FAQ,
            )


def fetch_order(order_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT order_id, status, carrier, tracking, eta
            FROM orders
            WHERE order_id = ?
            """,
            (order_id,),
        ).fetchone()
    return dict(row) if row else None


def list_order_ids() -> list[str]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT order_id FROM orders ORDER BY order_id"
        ).fetchall()
    return [row["order_id"] for row in rows]


def fetch_faq_articles() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT title, keywords, answer FROM faq ORDER BY id"
        ).fetchall()
    articles = []
    for row in rows:
        articles.append(
            {
                "title": row["title"],
                "keywords": [k.strip() for k in row["keywords"].split(",") if k.strip()],
                "answer": row["answer"],
            }
        )
    return articles


init_db()
