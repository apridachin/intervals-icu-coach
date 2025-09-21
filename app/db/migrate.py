from pathlib import Path
from app.db.connect import get_connection

MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def run_migrations():
    """Run all pending migrations"""

    # Create migrations table if it doesn't exist
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

        # Get applied migrations
        cursor = conn.cursor()
        cursor.execute("SELECT version FROM schema_migrations")
        applied = {row['version'] for row in cursor.fetchall()}

    # Get all migration files
    migrations = sorted(MIGRATIONS_DIR.glob("V*.sql"))

    for migration_file in migrations:
        version = migration_file.stem

        if version in applied:
            print(f"Skipping {version} (already applied)")
            continue

        print(f"Applying {version}...")

        # Read and execute migration
        with open(migration_file) as f:
            sql = f.read()

        with get_connection() as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.executescript(sql)
            conn.execute(
                "INSERT INTO schema_migrations (version) VALUES (?)",
                (version,)
            )
            conn.commit()

        print(f"Applied {version}")


if __name__ == "__main__":
    run_migrations()