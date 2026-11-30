"""Integration tests against the local MySQL database.

Run scripts/init_db.py first. Each mutating test rolls back.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.sql_exec import iter_statements, load_env  # noqa: E402

import mysql.connector  # noqa: E402
from mysql.connector import Error as MySQLError  # noqa: E402


def connect():
    """Open a transaction-capable connection to the sample database.

    Input: none. Reads .env.
    Output: a connection with autocommit disabled.
    """
    settings = load_env(ROOT / ".env")
    # mysql.connector.connect returns a DB-API connection for raw SQL.
    return mysql.connector.connect(
        host=settings.get("MYSQL_HOST", "localhost"),
        port=int(settings.get("MYSQL_PORT", "3306")),
        user=settings["MYSQL_USER"],
        password=settings.get("MYSQL_PASSWORD", ""),
        database=settings.get("MYSQL_DATABASE", "abroad"),
        charset="utf8mb4",
        collation="utf8mb4_turkish_ci",
        autocommit=False,
    )


def run_script(connection, sql: str):
    """Execute a script and return the last result set.

    Input: connection and SQL text that may contain several statements.
    Output: list of tuples from the last SELECT, or an empty list.
    """
    cursor = connection.cursor()
    last = []
    try:
        for statement in iter_statements(sql):
            cursor.execute(statement)
            if cursor.with_rows:
                last = cursor.fetchall()
            while cursor.nextset():
                if cursor.with_rows:
                    last = cursor.fetchall()
    finally:
        cursor.close()
    return last


class MysqlSampleTests(unittest.TestCase):
    """Queries and constraints on the loaded sample."""

    @classmethod
    def setUpClass(cls) -> None:
        """Open one connection for the class.

        Input: none.
        Output: none. Stores the connection on the class.
        """
        cls.connection = connect()

    @classmethod
    def tearDownClass(cls) -> None:
        """Close the class connection.

        Input: none.
        Output: none.
        """
        cls.connection.close()

    def setUp(self) -> None:
        """Start from the committed seed.

        Input: none.
        Output: none. Rolls back anything a previous test left open.
        """
        self.connection.rollback()

    def tearDown(self) -> None:
        """Leave the seed unchanged.

        Input: none.
        Output: none.
        """
        self.connection.rollback()

    def query(self, sql: str, params=None):
        """Run one SELECT.

        Input: SQL and optional parameters.
        Output: fetched rows.
        """
        cursor = self.connection.cursor()
        try:
            cursor.execute(sql, params or ())
            return cursor.fetchall()
        finally:
            cursor.close()

    def test_table_counts(self) -> None:
        """The seed loaded the expected number of rows.

        Input: none.
        Output: none.
        """
        expected = {
            "User": 15,
            "Vehicle": 12,
            "StationOperator": 3,
            "ChargingStation": 6,
            "ChargingPoint": 16,
            "PaymentMethod": 12,
            "Reservation": 28,
            "ChargingSession": 22,
            "Payment": 22,
            "Review": 16,
        }
        for table, count in expected.items():
            name = "`User`" if table == "User" else table
            rows = self.query(f"SELECT COUNT(*) FROM {name}")
            self.assertEqual(rows[0][0], count, table)

    def test_routines_exist(self) -> None:
        """Triggers and procedures were created.

        Input: none.
        Output: none.
        """
        triggers = self.query(
            "SELECT COUNT(*) FROM information_schema.triggers WHERE trigger_schema = %s",
            ("abroad",),
        )
        procedures = self.query(
            "SELECT COUNT(*) FROM information_schema.routines "
            "WHERE routine_schema = %s AND routine_type = 'PROCEDURE'",
            ("abroad",),
        )
        self.assertEqual(triggers[0][0], 7)
        self.assertEqual(procedures[0][0], 3)

    def test_query_files_return_demo_rows(self) -> None:
        """Each planned query runs and the meeting rows are present.

        Input: the SQL files under sql/queries.
        Output: none.
        """
        folder = ROOT / "sql" / "queries"
        q01 = run_script(self.connection, (folder / "q01_available_points.sql").read_text(encoding="utf-8"))
        self.assertEqual([row[2] for row in q01], ["C1", "A1", "A2", "A3", "B1", "B2"])

        q04 = run_script(self.connection, (folder / "q04_cancel_rate.sql").read_text(encoding="utf-8"))
        self.assertEqual(len(q04), 1)
        self.assertEqual(q04[0][1], "Hakan")
        self.assertEqual(int(q04[0][3]), 6)
        self.assertEqual(int(q04[0][4]), 4)

        q07 = run_script(self.connection, (folder / "q07_top_stations.sql").read_text(encoding="utf-8"))
        self.assertEqual([row[1] for row in q07], ["Zorlu Center Şarj", "Kadıköy Rıhtım Şarj"])

        q10 = run_script(self.connection, (folder / "q10_dormant_users.sql").read_text(encoding="utf-8"))
        self.assertEqual([row[3] for row in q10], ["derya.ucar@abroad.test", "cem.aslan@abroad.test"])

        for name in (
            "q02_utilization.sql",
            "q03_peak_hours.sql",
            "q05_monthly_revenue.sql",
            "q06_payment_share.sql",
            "q08_operator_dashboard.sql",
            "q09_vehicle_activity.sql",
        ):
            rows = run_script(self.connection, (folder / name).read_text(encoding="utf-8"))
            self.assertGreater(len(rows), 0, name)

    def test_flask_station_sql_accepts_a_city(self) -> None:
        """The parameterized station query filters İstanbul.

        Input: the Flask SQL file and the city used by the page.
        Output: none.
        """
        sql = iter_statements(
            (ROOT / "sql" / "queries" / "flask_list_stations.sql").read_text(encoding="utf-8")
        )[0]
        rows = self.query(sql, ("İstanbul", "İstanbul"))
        cities = {row[2] for row in rows}
        self.assertEqual(cities, {"İstanbul"})
        self.assertGreaterEqual(len(rows), 3)

    def test_trigger_rejects_incompatible_connector(self) -> None:
        """A CHAdeMO vehicle cannot book a CCS2 point.

        Input: Okan's Leaf and point A2.
        Output: none. The insert must fail and roll back.
        """
        with self.assertRaises(MySQLError) as caught:
            self.query(
                "INSERT INTO Reservation (user_id, vehicle_id, point_id, start_time, end_time) "
                "VALUES (11, 7, 2, '2026-12-20 15:00:00', '2026-12-20 16:00:00')"
            )
        self.assertIn("Connector is not compatible", str(caught.exception))

    def test_procedure_rejects_overlap_and_accepts_a_free_slot(self) -> None:
        """sp_create_reservation locks the point and blocks the seeded slot.

        Input: point 2 is booked on 28 Dec 2026 from 10:00 to 11:00.
        Output: none. The free slot inserts, the overlap signals, then both roll back.
        """
        cursor = self.connection.cursor()
        try:
            cursor.execute(
                "CALL sp_create_reservation(6, 1, 2, '2026-12-20 15:00:00', '2026-12-20 16:00:00')"
            )
            while cursor.nextset():
                pass
            with self.assertRaises(MySQLError) as caught:
                cursor.execute(
                    "CALL sp_create_reservation(6, 1, 2, '2026-12-28 10:30:00', '2026-12-28 11:30:00')"
                )
                while cursor.nextset():
                    pass
            self.assertIn("Overlapping active reservation", str(caught.exception))
        finally:
            cursor.close()
        self.connection.rollback()

    def test_review_requires_a_completed_session(self) -> None:
        """Derya has no session, so her review is rejected.

        Input: user 12 and station 1.
        Output: none.
        """
        with self.assertRaises(MySQLError) as caught:
            self.query(
                "INSERT INTO Review (user_id, station_id, rating, comment) "
                "VALUES (12, 1, 5, 'olmamali')"
            )
        self.assertIn("completed session", str(caught.exception))

    def test_crud_scripts_roll_back(self) -> None:
        """Every member CRUD script runs and does not keep its demo rows.

        Input: sql/crud/*.sql.
        Output: none. The demo email is absent after rollback.
        """
        for path in sorted((ROOT / "sql" / "crud").glob("*.sql")):
            run_script(self.connection, path.read_text(encoding="utf-8"))
            self.connection.rollback()
        leftover = self.query(
            "SELECT COUNT(*) FROM `User` WHERE email = %s",
            ("demo.surucu@abroad.test",),
        )
        self.assertEqual(leftover[0][0], 0)


class FlaskTests(unittest.TestCase):
    """The station page reads the live database."""

    def test_stations_page_lists_sample_stations(self) -> None:
        """GET /stations returns active station names from MySQL.

        Input: none.
        Output: none. The response contains Zorlu Center and a city filter.
        """
        from app import create_app

        client = create_app().test_client()
        response = client.get("/stations")
        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("Zorlu Center", page)
        self.assertIn("Kadıköy", page)
        self.assertNotIn("Bilkent", page)

    def test_city_filter(self) -> None:
        """The İstanbul filter hides Ankara and İzmir.

        Input: city query parameter.
        Output: none.
        """
        from app import create_app

        client = create_app().test_client()
        response = client.get("/stations", query_string={"city": "İstanbul"})
        page = response.get_data(as_text=True)
        self.assertIn("Zorlu Center", page)
        self.assertNotIn("Kızılay", page)
        self.assertNotIn("Alsancak", page)


if __name__ == "__main__":
    unittest.main()
