"""Station list route.

GET /stations runs one parameterized raw SQL query. The SQL file is the
meeting requirement for a query executed through Flask.
"""

from pathlib import Path

from flask import Blueprint, render_template, request

from app.db import get_connection
from scripts.sql_exec import iter_statements

ROOT = Path(__file__).resolve().parents[1]
STATION_SQL = ROOT / "sql" / "queries" / "flask_list_stations.sql"

stations_bp = Blueprint("stations", __name__)


def _station_sql() -> str:
    """Load the station query.

    Input: none. Reads sql/queries/flask_list_stations.sql.
    Output: the SELECT text without a trailing semicolon.
    """
    statements = iter_statements(STATION_SQL.read_text(encoding="utf-8"))
    if len(statements) != 1:
        raise RuntimeError("flask_list_stations.sql must contain one statement")
    return statements[0]


@stations_bp.get("/")
@stations_bp.get("/stations")
def list_stations():
    """Show active stations, optionally filtered by city.

    Input: optional query parameter city.
    Output: rendered stations page, or the same page with a database error.
    """
    city = request.args.get("city", "").strip() or None
    rows = []
    cities = []
    error = None
    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            # Distinct cities for the filter. Input: none. Output: city names.
            cursor.execute(
                "SELECT DISTINCT city FROM ChargingStation "
                "WHERE status = 'active' ORDER BY city"
            )
            cities = [row["city"] for row in cursor.fetchall()]
            # Station list. Both placeholders receive the same city value.
            cursor.execute(_station_sql(), (city, city))
            rows = cursor.fetchall()
        finally:
            cursor.close()
    except Exception as exc:
        error = str(exc)
    finally:
        if connection is not None:
            connection.close()

    return render_template(
        "stations.html",
        rows=rows,
        cities=cities,
        city=city or "",
        error=error,
    )
