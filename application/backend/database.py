"""
SQLite Database connection helper for SBSM FastAPI backend.
"""

import os
import sqlite3
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DB_DIR = ROOT_DIR / "application" / "database"
DEFAULT_DB_PATH = DB_DIR / "sbsm.db"


def get_db_path() -> Path:
    custom = os.environ.get("SBSM_DB_PATH")
    return Path(custom) if custom else DEFAULT_DB_PATH


def ensure_database_initialized() -> None:
    db_path = get_db_path()
    if not db_path.exists():
        if str(DB_DIR) not in sys.path:
            sys.path.insert(0, str(DB_DIR))
        import seed_database
        seed_database.main()


def get_connection() -> sqlite3.Connection:
    ensure_database_initialized()
    conn = sqlite3.connect(get_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn
