"""Create the ABROAD database, load the schema, routines, and sample seed.

Reads connection settings from .env in the repository root. The script drops
the ten project tables and recreates them. It does not touch other databases.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.sql_exec import load_env, load_sql_file


def connect(settings: dict[str, str]):
    """Open a MySQL connection without selecting the application database.

    Input: settings from .env. MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD.
    Output: a mysql.connector connection. The caller closes it.
    """
    import mysql.connector

    return mysql.connector.connect(
        host=settings.get("MYSQL_HOST", "localhost"),
        port=int(settings.get("MYSQL_PORT", "3306")),
        user=settings["MYSQL_USER"],
        password=settings.get("MYSQL_PASSWORD", ""),
        autocommit=True,
    )


def main() -> None:
    """Rebuild the abroad database from the SQL files.

    Input: none. Uses .env and the sql directory.
    Output: none. Prints the table count when the load finishes.
    """
    settings = load_env(ROOT / ".env")
    database = settings.get("MYSQL_DATABASE", "abroad")
    connection = connect(settings)
    try:
        cursor = connection.cursor()
        # Session clock is Turkey time so TIMESTAMP seed values stay on the meeting dates.
        cursor.execute("SET NAMES utf8mb4 COLLATE utf8mb4_turkish_ci")
        cursor.execute("SET time_zone = '+03:00'")
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{database}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_turkish_ci"
        )
        cursor.execute(f"USE `{database}`")
        cursor.close()

        sql_root = ROOT / "sql"
        for path in sorted((sql_root / "schema").glob("*.sql")):
            load_sql_file(connection, path)
        for path in sorted((sql_root / "procedures").glob("*.sql")):
            load_sql_file(connection, path, routine=True)
        for path in sorted((sql_root / "triggers").glob("*.sql")):
            load_sql_file(connection, path, routine=True)
        for path in sorted((sql_root / "seed").glob("*.sql")):
            load_sql_file(connection, path)

        cursor = connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM information_schema.tables "
            "WHERE table_schema = %s",
            (database,),
        )
        (count,) = cursor.fetchone()
        cursor.close()
    finally:
        connection.close()
    print(f"Loaded database {database} with {count} tables.")


if __name__ == "__main__":
    main()
