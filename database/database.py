import sqlite3
import os
from pathlib import Path
from contextlib import contextmanager
from flask import g, current_app
from config import Config, BASE_DIR


def get_db_path(custom_path=None):
    """Determine the active database path."""
    if custom_path:
        return Path(custom_path)
    if current_app and current_app.config.get('DATABASE_PATH'):
        return Path(current_app.config['DATABASE_PATH'])
    return Config.DATABASE_PATH


def get_db(db_path=None):
    """Get a database connection for current Flask request context or independent connection."""
    target_path = get_db_path(db_path)
    
    # If running within a Flask request context, reuse connection on g
    try:
        if 'db' not in g or g.db_path != str(target_path):
            # Ensure parent directory exists
            target_path.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(str(target_path), timeout=10.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            g.db = conn
            g.db_path = str(target_path)
        return g.db
    except RuntimeError:
        # Outside Flask application context (CLI, scripts, standalone tests)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(target_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn


def close_db(e=None):
    """Close the Flask request context database connection."""
    try:
        db = g.pop('db', None)
        if db is not None:
            db.close()
    except RuntimeError:
        pass


def init_db(db_path=None):
    """Initialize the SQLite database schema if not already created."""
    target_path = get_db_path(db_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    
    schema_file = BASE_DIR / 'database' / 'schema.sql'
    if not schema_file.exists():
        raise FileNotFoundError(f"Schema file not found at {schema_file}")
        
    with open(schema_file, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    conn = sqlite3.connect(str(target_path))
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(schema_sql)
        conn.commit()
    finally:
        conn.close()


@contextmanager
def db_transaction(db_path=None):
    """Context manager for database transactions with automatic commit/rollback."""
    conn = get_db(db_path)
    is_flask_managed = False
    try:
        if 'db' in g:
            is_flask_managed = True
    except RuntimeError:
        is_flask_managed = False

    try:
        yield conn
        conn.commit()
    except Exception as err:
        conn.rollback()
        raise err
    finally:
        if not is_flask_managed:
            conn.close()


def execute_query(query, params=(), db_path=None):
    """Execute a write/update query safely with parameters and return lastrowid / rowcount."""
    with db_transaction(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.lastrowid, cursor.rowcount


def fetch_one(query, params=(), db_path=None):
    """Fetch a single row from the database."""
    conn = get_db(db_path)
    is_flask_managed = False
    try:
        if 'db' in g:
            is_flask_managed = True
    except RuntimeError:
        is_flask_managed = False

    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        if not is_flask_managed:
            conn.close()


def fetch_all(query, params=(), db_path=None):
    """Fetch all matching rows from the database."""
    conn = get_db(db_path)
    is_flask_managed = False
    try:
        if 'db' in g:
            is_flask_managed = True
    except RuntimeError:
        is_flask_managed = False

    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(r) for r in rows] if rows else []
    finally:
        if not is_flask_managed:
            conn.close()
