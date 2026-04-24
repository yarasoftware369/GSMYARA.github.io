import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "yara1_shop.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    conn = get_connection()
    c = conn.cursor()

    # Purchasing (Stock In)
    c.execute("""
        CREATE TABLE IF NOT EXISTS purchases (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT NOT NULL,
            brand       TEXT NOT NULL,
            model       TEXT NOT NULL,
            imei        TEXT,
            color       TEXT,
            storage     TEXT,
            condition   TEXT,
            supplier    TEXT,
            cost_price  REAL NOT NULL,
            quantity    INTEGER DEFAULT 1,
            notes       TEXT
        )
    """)

    # Sales
    c.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            date         TEXT NOT NULL,
            brand        TEXT NOT NULL,
            model        TEXT NOT NULL,
            imei         TEXT,
            color        TEXT,
            storage      TEXT,
            sale_price   REAL NOT NULL,
            customer     TEXT,
            contact      TEXT,
            payment_mode TEXT DEFAULT 'Cash',
            notes        TEXT
        )
    """)

    # Repair Records
    c.execute("""
        CREATE TABLE IF NOT EXISTS repairs (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            date_in      TEXT NOT NULL,
            date_out     TEXT,
            customer     TEXT NOT NULL,
            contact      TEXT,
            brand        TEXT NOT NULL,
            model        TEXT NOT NULL,
            imei         TEXT,
            chipset      TEXT,
            problem      TEXT,
            tools        TEXT,
            technician   TEXT,
            status       TEXT DEFAULT 'Pending',
            repair_cost  REAL DEFAULT 0,
            advance_paid REAL DEFAULT 0,
            notes        TEXT
        )
    """)

    conn.commit()
    conn.close()


# ─── PURCHASE CRUD ────────────────────────────────────────────────────────────

def add_purchase(data: dict):
    conn = get_connection()
    conn.execute("""
        INSERT INTO purchases
            (date, brand, model, imei, color, storage, condition,
             supplier, cost_price, quantity, notes)
        VALUES
            (:date, :brand, :model, :imei, :color, :storage, :condition,
             :supplier, :cost_price, :quantity, :notes)
    """, data)
    conn.commit()
    conn.close()


def get_all_purchases(search=""):
    conn = get_connection()
    q = f"%{search}%"
    rows = conn.execute("""
        SELECT * FROM purchases
        WHERE brand LIKE ? OR model LIKE ? OR supplier LIKE ? OR imei LIKE ?
        ORDER BY id DESC
    """, (q, q, q, q)).fetchall()
    conn.close()
    return rows


def delete_purchase(row_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM purchases WHERE id=?", (row_id,))
    conn.commit()
    conn.close()


# ─── SALES CRUD ───────────────────────────────────────────────────────────────

def add_sale(data: dict):
    conn = get_connection()
    conn.execute("""
        INSERT INTO sales
            (date, brand, model, imei, color, storage,
             sale_price, customer, contact, payment_mode, notes)
        VALUES
            (:date, :brand, :model, :imei, :color, :storage,
             :sale_price, :customer, :contact, :payment_mode, :notes)
    """, data)
    conn.commit()
    conn.close()


def get_all_sales(search=""):
    conn = get_connection()
    q = f"%{search}%"
    rows = conn.execute("""
        SELECT * FROM sales
        WHERE brand LIKE ? OR model LIKE ? OR customer LIKE ? OR imei LIKE ?
        ORDER BY id DESC
    """, (q, q, q, q)).fetchall()
    conn.close()
    return rows


def delete_sale(row_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM sales WHERE id=?", (row_id,))
    conn.commit()
    conn.close()


# ─── REPAIR CRUD ──────────────────────────────────────────────────────────────

def add_repair(data: dict):
    conn = get_connection()
    conn.execute("""
        INSERT INTO repairs
            (date_in, date_out, customer, contact, brand, model, imei,
             chipset, problem, tools, technician, status, repair_cost,
             advance_paid, notes)
        VALUES
            (:date_in, :date_out, :customer, :contact, :brand, :model, :imei,
             :chipset, :problem, :tools, :technician, :status, :repair_cost,
             :advance_paid, :notes)
    """, data)
    conn.commit()
    conn.close()


def get_all_repairs(search="", status_filter="All"):
    conn = get_connection()
    q = f"%{search}%"
    if status_filter == "All":
        rows = conn.execute("""
            SELECT * FROM repairs
            WHERE brand LIKE ? OR model LIKE ? OR customer LIKE ? OR imei LIKE ?
            ORDER BY id DESC
        """, (q, q, q, q)).fetchall()
    else:
        rows = conn.execute("""
            SELECT * FROM repairs
            WHERE (brand LIKE ? OR model LIKE ? OR customer LIKE ? OR imei LIKE ?)
              AND status = ?
            ORDER BY id DESC
        """, (q, q, q, q, status_filter)).fetchall()
    conn.close()
    return rows


def update_repair_status(row_id: int, status: str, date_out: str = ""):
    conn = get_connection()
    conn.execute(
        "UPDATE repairs SET status=?, date_out=? WHERE id=?",
        (status, date_out, row_id)
    )
    conn.commit()
    conn.close()


def delete_repair(row_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM repairs WHERE id=?", (row_id,))
    conn.commit()
    conn.close()


# ─── DASHBOARD STATS ──────────────────────────────────────────────────────────

def get_dashboard_stats():
    conn = get_connection()
    stats = {}
    stats["total_purchases"] = conn.execute("SELECT COUNT(*) FROM purchases").fetchone()[0]
    stats["total_sales"] = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    stats["total_repairs"] = conn.execute("SELECT COUNT(*) FROM repairs").fetchone()[0]
    stats["pending_repairs"] = conn.execute(
        "SELECT COUNT(*) FROM repairs WHERE status='Pending'"
    ).fetchone()[0]
    stats["revenue"] = conn.execute("SELECT COALESCE(SUM(sale_price),0) FROM sales").fetchone()[0]
    stats["cost"] = conn.execute("SELECT COALESCE(SUM(cost_price),0) FROM purchases").fetchone()[0]
    stats["repair_income"] = conn.execute(
        "SELECT COALESCE(SUM(repair_cost),0) FROM repairs WHERE status='Success'"
    ).fetchone()[0]
    conn.close()
    return stats
