import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "pallets.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS pallet_movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            movement_type TEXT NOT NULL CHECK (movement_type IN ('OUT', 'IN')),
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            movement_date TEXT NOT NULL,
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
        );
        """)


def add_customer(name: str):
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Nama customer tidak boleh kosong.")
    with get_connection() as conn:
        conn.execute("INSERT INTO customers (name) VALUES (?)", (clean_name,))


def get_customers_with_summary():
    query = """
    SELECT
        c.id,
        c.name,
        COALESCE(SUM(CASE WHEN pm.movement_type = 'OUT' THEN pm.quantity ELSE 0 END), 0) AS total_out,
        COALESCE(SUM(CASE WHEN pm.movement_type = 'IN' THEN pm.quantity ELSE 0 END), 0) AS total_in,
        COALESCE(SUM(CASE WHEN pm.movement_type = 'OUT' THEN pm.quantity ELSE -pm.quantity END), 0) AS balance
    FROM customers c
    LEFT JOIN pallet_movements pm ON c.id = pm.customer_id
    GROUP BY c.id, c.name
    ORDER BY c.name ASC;
    """
    with get_connection() as conn:
        return conn.execute(query).fetchall()

def get_customer_balance(customer_id: int) -> int:
    query = """
    SELECT
        COALESCE(SUM(CASE WHEN movement_type = 'OUT' THEN quantity ELSE -quantity END), 0) AS balance
    FROM pallet_movements
    WHERE customer_id = ?;
    """
    with get_connection() as conn:
        row = conn.execute(query, (customer_id,)).fetchone()
        return int(row["balance"]) if row else 0

def add_movement(customer_id: int, movement_type: str, quantity: int, movement_date: str, notes: str = ""):
    if movement_type not in ("OUT", "IN"):
        raise ValueError("Tipe transaksi harus OUT atau IN.")
    if quantity <= 0:
        raise ValueError("Jumlah palet harus lebih dari 0.")
    if not movement_date:
        raise ValueError("Tanggal transaksi wajib diisi.")

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO pallet_movements (customer_id, movement_type, quantity, movement_date, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (customer_id, movement_type, quantity, movement_date, notes.strip()),
        )


def get_movements(customer_id: int | None = None):
    base_query = """
    SELECT
        pm.id,
        c.name AS customer_name,
        pm.customer_id,
        pm.movement_type,
        pm.quantity,
        pm.movement_date,
        pm.notes
    FROM pallet_movements pm
    JOIN customers c ON pm.customer_id = c.id
    """
    params = []
    if customer_id:
        base_query += " WHERE pm.customer_id = ?"
        params.append(customer_id)
    base_query += " ORDER BY pm.movement_date DESC, pm.id DESC;"

    with get_connection() as conn:
        return conn.execute(base_query, params).fetchall()


def delete_movement(movement_id: int):
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM pallet_movements WHERE id = ?", (movement_id,))
        if cur.rowcount == 0:
            raise ValueError("Transaksi tidak ditemukan.")