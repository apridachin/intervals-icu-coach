import sqlite3
from pathlib import Path
from contextlib import contextmanager

DATABASE_PATH = Path("data/icu_coach.db")


def default_dict_factory(cursor, row):
    """Convert SQLite rows to dictionaries"""
    fields = [column[0] for column in cursor.description]
    return dict(zip(fields, row))


@contextmanager
def get_connection():
    """Get a database connection"""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(DATABASE_PATH))
    conn.row_factory = default_dict_factory
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def get_cursor():
    """Get a database cursor"""
    with get_connection() as conn:
        cursor = conn.cursor()
        yield cursor
        conn.commit()