"""Centralized SQLite3 connection and auto-initialization helper for UniHive."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3

DATABASE_DIR = Path(__file__).resolve().parent
DATABASE_FILE = DATABASE_DIR / "unihive.sqlite3"
SCHEMA_FILE = DATABASE_DIR / "unihive_schema.sql"


def ensure_database_initialized(db_path: Path = DATABASE_FILE) -> Path:
    """Create the database directory, SQLite3 file, and core schema if missing."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db_is_new = not db_path.exists() or db_path.stat().st_size == 0

    conn = sqlite3.connect(db_path, timeout=20.0)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        if db_is_new and SCHEMA_FILE.exists():
            conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        else:
            has_core_table = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='users_userprofile'"
            ).fetchone()
            if not has_core_table and SCHEMA_FILE.exists():
                conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()

    return db_path


@contextmanager
def get_db_connection(db_path: Path = DATABASE_FILE):
    """Yield a centralized SQLite3 connection with FK enforcement and WAL mode."""
    ensure_database_initialized(db_path)
    conn = sqlite3.connect(db_path, timeout=20.0)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        conn.execute("PRAGMA busy_timeout = 5000;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
