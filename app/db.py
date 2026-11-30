"""MySQL connection helper for raw SQL.

The Flask routes call get_connection and close it in a finally block.
Credentials come from the repository .env file.
"""

from __future__ import annotations

import sys
from pathlib import Path

import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.sql_exec import load_env


def get_connection():
    """Open a connection to the abroad database.

    Input: none. Reads MYSQL_* from .env.
    Output: an open mysql.connector connection using the Turkey session clock.
    The caller closes the connection.
    """
    settings = load_env(ROOT / ".env")
    # mysql.connector.connect returns a DB-API connection for raw SQL.
    connection = mysql.connector.connect(
        host=settings.get("MYSQL_HOST", "localhost"),
        port=int(settings.get("MYSQL_PORT", "3306")),
        user=settings["MYSQL_USER"],
        password=settings.get("MYSQL_PASSWORD", ""),
        database=settings.get("MYSQL_DATABASE", "abroad"),
        charset="utf8mb4",
    )
    cursor = connection.cursor()
    try:
        # Match the schema collation so Turkish literals compare with city names.
        cursor.execute("SET NAMES utf8mb4 COLLATE utf8mb4_turkish_ci")
        cursor.execute("SET time_zone = '+03:00'")
    finally:
        cursor.close()
    return connection
