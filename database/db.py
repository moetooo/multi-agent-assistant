"""Database module - SQLite (local) + AlloyDB via DATABASE_URL (cloud).
Follows the Google Codelabs AlloyDB pattern using direct DATABASE_URL connection."""
import os
import sqlite3
import sqlalchemy
from sqlalchemy import text

# Check if AlloyDB/PostgreSQL config is present
DATABASE_URL = os.environ.get("DATABASE_URL")
ALLOYDB_ENABLED = bool(DATABASE_URL)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "caresync.db")

# --- PostgreSQL Schema (AlloyDB with extensions) ---
PG_SETUP_STATEMENTS = [
    # Enable extensions (Codelab pattern)
    "CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE",
    "CREATE EXTENSION IF NOT EXISTS vector",

    # Tables
    """CREATE TABLE IF NOT EXISTS family_members (
        id SERIAL PRIMARY KEY,
        name TEXT NOT NULL,
        role TEXT NOT NULL,
        relationship TEXT,
        phone TEXT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS medications (
        id SERIAL PRIMARY KEY,
        patient_id INTEGER NOT NULL REFERENCES family_members(id),
        name TEXT NOT NULL,
        dosage TEXT NOT NULL,
        frequency TEXT NOT NULL,
        refill_date TEXT,
        quantity_remaining INTEGER,
        notes TEXT,
        notes_vector VECTOR(768),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS appointments (
        id SERIAL PRIMARY KEY,
        patient_id INTEGER NOT NULL REFERENCES family_members(id),
        doctor_name TEXT NOT NULL,
        specialty TEXT,
        date_time TEXT NOT NULL,
        location TEXT,
        notes TEXT,
        status TEXT DEFAULT 'upcoming',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS shopping_list (
        id SERIAL PRIMARY KEY,
        item TEXT NOT NULL,
        category TEXT NOT NULL,
        urgency TEXT DEFAULT 'normal',
        status TEXT DEFAULT 'pending',
        added_by TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS care_tasks (
        id SERIAL PRIMARY KEY,
        title TEXT NOT NULL,
        description TEXT,
        assigned_to TEXT,
        due_date TEXT,
        status TEXT DEFAULT 'pending',
        priority TEXT DEFAULT 'medium',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
]

# --- SQLite Schema (local development) ---
SQLITE_SCHEMA = [
    """CREATE TABLE IF NOT EXISTS family_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        role TEXT NOT NULL,
        relationship TEXT,
        phone TEXT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS medications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        dosage TEXT NOT NULL,
        frequency TEXT NOT NULL,
        refill_date TEXT,
        quantity_remaining INTEGER,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES family_members(id)
    )""",
    """CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        doctor_name TEXT NOT NULL,
        specialty TEXT,
        date_time TEXT NOT NULL,
        location TEXT,
        notes TEXT,
        status TEXT DEFAULT 'upcoming',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES family_members(id)
    )""",
    """CREATE TABLE IF NOT EXISTS shopping_list (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item TEXT NOT NULL,
        category TEXT NOT NULL,
        urgency TEXT DEFAULT 'normal',
        status TEXT DEFAULT 'pending',
        added_by TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS care_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        assigned_to TEXT,
        due_date TEXT,
        status TEXT DEFAULT 'pending',
        priority TEXT DEFAULT 'medium',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
]

# --- AlloyDB Connection Pool (Codelab DATABASE_URL pattern) ---
_pool = None


def _get_pool():
    """Create SQLAlchemy engine from DATABASE_URL (Codelab pattern)."""
    global _pool
    if _pool is not None:
        return _pool

    # DATABASE_URL format: postgresql+pg8000://postgres:<password>@<IP>:5432/caresync
    _pool = sqlalchemy.create_engine(
        DATABASE_URL,
        pool_size=5,
        max_overflow=2,
        pool_timeout=30,
        pool_recycle=1800,
    )
    return _pool


# --- Unified Query Helpers ---

def _convert_params(query, params):
    """Convert ? placeholder query + tuple params to :p0, :p1 style for SQLAlchemy."""
    if not params:
        return query, {}
    sa_params = {}
    new_query = query
    for i, val in enumerate(params):
        key = f"p{i}"
        sa_params[key] = val
        new_query = new_query.replace("?", f":{key}", 1)
    return new_query, sa_params


def execute_query(query, params=None, fetch=False):
    """Execute a query. Uses SQLAlchemy for AlloyDB, raw sqlite3 for local."""
    if ALLOYDB_ENABLED:
        pool = _get_pool()
        sa_query, sa_params = _convert_params(query, params)
        with pool.connect() as conn:
            result = conn.execute(text(sa_query), sa_params)
            if fetch:
                rows = [dict(row._mapping) for row in result]
                return rows
            else:
                conn.commit()
                return True
    else:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        if fetch:
            rows = [dict(r) for r in cursor.fetchall()]
            conn.close()
            return rows
        else:
            conn.commit()
            conn.close()
            return True


def execute_insert(query, params=None):
    """Execute an INSERT and return the last inserted ID."""
    if ALLOYDB_ENABLED:
        pool = _get_pool()
        sa_query, sa_params = _convert_params(query, params)
        if "RETURNING" not in sa_query.upper():
            sa_query = sa_query.rstrip(";") + " RETURNING id"
        with pool.connect() as conn:
            result = conn.execute(text(sa_query), sa_params)
            row = result.fetchone()
            conn.commit()
            return row[0] if row else None
    else:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        last_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return last_id


def init_db():
    """Creates all tables (+ AlloyDB extensions if cloud)."""
    if ALLOYDB_ENABLED:
        pool = _get_pool()
        with pool.connect() as conn:
            for stmt in PG_SETUP_STATEMENTS:
                try:
                    conn.execute(text(stmt))
                except Exception as e:
                    # Extensions may fail locally, that's ok
                    print(f"Note: {e}")
            conn.commit()
        print("AlloyDB database initialized successfully.")
    else:
        conn = sqlite3.connect(DB_PATH)
        for stmt in SQLITE_SCHEMA:
            conn.execute(stmt)
        conn.commit()
        conn.close()
        print("SQLite database initialized successfully.")


# Auto-initialize on import
init_db()
