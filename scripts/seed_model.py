"""Sample data for the ABROAD meeting database.

This module is the single source for sql/seed/*.sql. It checks the same
rules the triggers enforce, plus overlap, which MySQL cannot enforce with a
trigger on Reservation. Run this file to regenerate the seed SQL.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED_DIR = ROOT / "sql" / "seed"

# bcrypt hash of the shared sample password Test1234!
PASSWORD_HASH = "$2b$12$ZnTdt2xW9pg4VuEr5Y53puDL90uU7MUGhp9qx2nJYuToWbBUQ0Phq"


@dataclass(frozen=True)
class User:
    """One account row. ids match the INSERT order used in the seed."""

    user_id: int
    first_name: str
    last_name: str
    email: str
    phone: str | None
    role: str
    balance: str
    created_at: str


@dataclass(frozen=True)
class Station:
    """One charging station, including the hours the reservation trigger checks."""

    station_id: int
    operator_id: int
    name: str
    address: str
    city: str
    district: str
    latitude: str
    longitude: str
    open_time: str
    close_time: str
    status: str


@dataclass(frozen=True)
class Point:
    """One charger. price_per_kwh is the tariff used to snapshot session cost."""

    point_id: int
    station_id: int
    point_no: str
    connector_type: str
    power_kw: str
    price_per_kwh: str
    status: str


@dataclass(frozen=True)
class Vehicle:
    """One vehicle. connector_type drives the compatibility rule."""

    vehicle_id: int
    user_id: int
    plate: str
    make: str
    model: str
    battery_kwh: str
    connector_type: str


@dataclass(frozen=True)
class Method:
    """One saved payment method. is_default is true for exactly one row per user."""

    method_id: int
    user_id: int
    type: str
    label: str
    masked_ref: str
    is_default: bool


@dataclass(frozen=True)
class Reservation:
    """One booking. energy_kwh is set only when a completed session is generated."""

    reservation_id: int
    user_id: int
    vehicle_id: int
    point_id: int
    start: str
    end: str
    status: str
    energy_kwh: str | None = None


@dataclass(frozen=True)
class Review:
    """One station review. created_at must follow the user's completed session."""

    user_id: int
    station_id: int
    rating: int
    comment: str
    created_at: str


USERS: tuple[User, ...] = (
    User(1, "Ayşe", "Demir", "ayse.admin@abroad.test", "+905551000001", "admin", "0.00", "2026-01-10 09:00:00"),
    User(2, "Can", "Kaya", "can.admin@abroad.test", None, "admin", "0.00", "2026-01-10 09:30:00"),
    User(3, "Deniz", "Acar", "deniz.acar@zorlu.test", "+905551000003", "operator", "0.00", "2026-02-02 10:00:00"),
    User(4, "Ece", "Bulut", "ece.bulut@esarj.test", "+905551000004", "operator", "0.00", "2026-02-03 10:00:00"),
    User(5, "Emre", "Koç", "emre.koc@voltrun.test", "+905551000005", "operator", "0.00", "2026-02-04 10:00:00"),
    User(6, "Elif", "Yılmaz", "elif.yilmaz@abroad.test", "+905551000006", "user", "500.00", "2026-03-02 11:00:00"),
    User(7, "Burak", "Öz", "burak.oz@abroad.test", "+905551000007", "user", "800.00", "2026-03-15 11:00:00"),
    User(8, "Selin", "Aydın", "selin.aydin@abroad.test", "+905551000008", "user", "200.00", "2026-04-01 11:00:00"),
    User(9, "Kerem", "Şahin", "kerem.sahin@abroad.test", "+905551000009", "user", "1500.00", "2026-04-20 11:00:00"),
    User(10, "Zeynep", "Arslan", "zeynep.arslan@abroad.test", "+905551000010", "user", "100.00", "2026-05-05 11:00:00"),
    User(11, "Okan", "Polat", "okan.polat@abroad.test", "+905551000011", "user", "350.00", "2026-05-18 11:00:00"),
    User(12, "Derya", "Uçar", "derya.ucar@abroad.test", "+905551000012", "user", "0.00", "2026-02-01 11:00:00"),
    User(13, "Hakan", "Çelik", "hakan.celik@abroad.test", "+905551000013", "user", "250.00", "2026-06-01 11:00:00"),
    User(14, "Nazlı", "Er", "nazli.er@abroad.test", "+905551000014", "user", "600.00", "2026-06-12 11:00:00"),
    User(15, "Cem", "Aslan", "cem.aslan@abroad.test", "+905551000015", "user", "50.00", "2026-03-20 11:00:00"),
)

OPERATORS: tuple[tuple[int, int, str, str, str], ...] = (
    (1, 3, "Zorlu Enerji A.Ş.", "1234567890", "+902121110001"),
    (2, 4, "Eşarj Şarj A.Ş.", "2345678901", "+902121110002"),
    (3, 5, "Voltrun Enerji A.Ş.", "3456789012", "+902121110003"),
)

STATIONS: tuple[Station, ...] = (
    Station(1, 1, "Zorlu Center Şarj", "Esentepe Mah. Büyükdere Cad. No:199", "İstanbul", "Şişli", "41.066200", "29.012800", "00:00:00", "23:59:59", "active"),
    Station(2, 1, "Kadıköy Rıhtım Şarj", "Rıhtım Cad. No:12", "İstanbul", "Kadıköy", "40.992500", "29.023400", "08:00:00", "22:00:00", "active"),
    Station(3, 1, "Levent DC Park", "Levent Mah. Çamlık Sok. No:4", "İstanbul", "Beşiktaş", "41.082100", "29.011200", "00:00:00", "23:59:59", "active"),
    Station(4, 2, "Kızılay Şarj", "Atatürk Bulvarı No:45", "Ankara", "Çankaya", "39.920000", "32.854000", "08:00:00", "22:00:00", "active"),
    Station(5, 2, "Bilkent Otopark", "Üniversiteler Mah. No:1", "Ankara", "Çankaya", "39.868200", "32.749100", "00:00:00", "23:59:59", "maintenance"),
    Station(6, 3, "Alsancak Sahil", "Kordon Boyu No:8", "İzmir", "Konak", "38.438600", "27.142200", "08:00:00", "23:00:00", "active"),
)

POINTS: tuple[Point, ...] = (
    Point(1, 1, "A1", "Type2", "22.00", "6.50", "operational"),
    Point(2, 1, "A2", "CCS2", "120.00", "9.90", "operational"),
    Point(3, 1, "A3", "CCS2", "180.00", "11.50", "operational"),
    Point(4, 2, "B1", "Type2", "11.00", "5.90", "operational"),
    Point(5, 2, "B2", "CCS2", "50.00", "8.50", "operational"),
    Point(6, 3, "C1", "CCS2", "150.00", "10.50", "operational"),
    Point(7, 3, "C2", "CHAdeMO", "50.00", "8.90", "operational"),
    Point(8, 3, "C3", "Type2", "22.00", "6.40", "maintenance"),
    Point(9, 4, "D1", "CCS2", "90.00", "9.20", "operational"),
    Point(10, 4, "D2", "Type2", "22.00", "6.10", "operational"),
    Point(11, 4, "D3", "CCS2", "60.00", "8.70", "operational"),
    Point(12, 5, "E1", "CCS2", "120.00", "9.50", "operational"),
    Point(13, 5, "E2", "Type2", "7.40", "5.50", "operational"),
    Point(14, 6, "F1", "CCS2", "100.00", "9.40", "operational"),
    Point(15, 6, "F2", "Type2", "22.00", "6.20", "operational"),
    Point(16, 6, "F3", "CCS2", "150.00", "10.80", "out_of_service"),
)

VEHICLES: tuple[Vehicle, ...] = (
    Vehicle(1, 6, "34ELF001", "Togg", "T10X", "88.50", "CCS2"),
    Vehicle(2, 6, "34ELF002", "Renault", "Megane E-Tech", "60.00", "CCS2"),
    Vehicle(3, 7, "06BRK001", "Tesla", "Model Y", "75.00", "CCS2"),
    Vehicle(4, 8, "35SEL001", "Hyundai", "Ioniq 5", "77.40", "CCS2"),
    Vehicle(5, 9, "34KRM001", "BYD", "Atto 3", "60.50", "CCS2"),
    Vehicle(6, 10, "16ZYN001", "MG", "MG4", "64.00", "CCS2"),
    Vehicle(7, 11, "34OKN001", "Nissan", "Leaf", "40.00", "CHAdeMO"),
    Vehicle(8, 13, "34HKN001", "Togg", "T10X", "52.40", "CCS2"),
    Vehicle(9, 14, "35NZL001", "Tesla", "Model Y", "78.10", "CCS2"),
    Vehicle(10, 15, "06CEM001", "Renault", "Megane E-Tech", "60.00", "CCS2"),
    Vehicle(11, 12, "34DRY001", "MG", "MG4", "64.00", "CCS2"),
    Vehicle(12, 9, "34KRM002", "Fiat", "500e", "42.00", "Type2"),
)

METHODS: tuple[Method, ...] = (
    Method(1, 6, "credit_card", "İş Bankası", "**** **** **** 4242", True),
    Method(2, 6, "wallet", "Cüzdan", "WALLET", False),
    Method(3, 7, "debit_card", "Ziraat Bankası", "**** **** **** 1881", True),
    Method(4, 8, "credit_card", "Yapı Kredi", "**** **** **** 2222", True),
    Method(5, 8, "wallet", "Cüzdan", "WALLET", False),
    Method(6, 9, "credit_card", "Garanti", "**** **** **** 3333", True),
    Method(7, 10, "wallet", "Cüzdan", "WALLET", True),
    Method(8, 11, "credit_card", "Akbank", "**** **** **** 4444", True),
    Method(9, 13, "debit_card", "Halkbank", "**** **** **** 5555", True),
    Method(10, 14, "credit_card", "QNB", "**** **** **** 6666", True),
    Method(11, 15, "credit_card", "DenizBank", "**** **** **** 7777", True),
    Method(12, 12, "credit_card", "TEB", "**** **** **** 8888", True),
)

RESERVATIONS: tuple[Reservation, ...] = (
    Reservation(1, 6, 1, 2, "2026-11-23 09:00:00", "2026-11-23 10:00:00", "completed", "32.500"),
    Reservation(2, 7, 3, 2, "2026-11-24 11:00:00", "2026-11-24 12:00:00", "completed", "28.000"),
    Reservation(3, 8, 4, 2, "2026-11-25 14:00:00", "2026-11-25 15:30:00", "completed", "40.000"),
    Reservation(4, 9, 5, 3, "2026-11-26 08:00:00", "2026-11-26 09:00:00", "completed", "22.000"),
    Reservation(5, 10, 6, 1, "2026-11-27 17:00:00", "2026-11-27 18:00:00", "completed", "18.000"),
    Reservation(6, 6, 2, 3, "2026-11-23 18:00:00", "2026-11-23 19:00:00", "completed", "25.000"),
    Reservation(7, 14, 9, 1, "2026-11-24 09:15:00", "2026-11-24 10:00:00", "completed", "12.000"),
    Reservation(8, 7, 3, 3, "2026-11-28 18:00:00", "2026-11-28 19:00:00", "completed", "30.000"),
    Reservation(9, 8, 4, 1, "2026-11-28 18:30:00", "2026-11-28 19:30:00", "completed", "15.500"),
    Reservation(10, 13, 8, 2, "2026-10-02 10:00:00", "2026-10-02 11:00:00", "cancelled"),
    Reservation(11, 13, 8, 5, "2026-10-04 10:00:00", "2026-10-04 11:00:00", "cancelled"),
    Reservation(12, 13, 8, 6, "2026-10-06 12:00:00", "2026-10-06 13:00:00", "cancelled"),
    Reservation(13, 13, 8, 9, "2026-10-08 15:00:00", "2026-10-08 16:00:00", "no_show"),
    Reservation(14, 13, 8, 5, "2026-11-24 13:00:00", "2026-11-24 14:00:00", "completed", "20.000"),
    Reservation(15, 13, 8, 6, "2026-11-26 16:00:00", "2026-11-26 17:00:00", "completed", "24.000"),
    Reservation(16, 15, 10, 9, "2026-07-15 10:00:00", "2026-07-15 11:00:00", "completed", "18.000"),
    Reservation(17, 11, 7, 7, "2026-11-25 13:00:00", "2026-11-25 14:30:00", "completed", "21.000"),
    Reservation(18, 14, 9, 2, "2026-12-28 10:00:00", "2026-12-28 11:00:00", "confirmed"),
    Reservation(19, 6, 1, 6, "2026-12-28 15:00:00", "2026-12-28 16:00:00", "confirmed"),
    Reservation(20, 9, 5, 11, "2026-11-25 19:00:00", "2026-11-25 20:00:00", "completed", "19.000"),
    Reservation(21, 10, 6, 10, "2026-11-26 09:00:00", "2026-11-26 10:00:00", "completed", "14.000"),
    Reservation(22, 8, 4, 14, "2026-11-27 11:00:00", "2026-11-27 12:00:00", "completed", "26.000"),
    Reservation(23, 7, 3, 15, "2026-11-28 08:30:00", "2026-11-28 09:30:00", "completed", "11.000"),
    Reservation(24, 6, 1, 4, "2026-11-23 16:00:00", "2026-11-23 17:00:00", "completed", "10.000"),
    Reservation(25, 14, 9, 5, "2026-11-29 12:00:00", "2026-11-29 13:00:00", "completed", "23.000"),
    Reservation(26, 8, 4, 4, "2026-11-29 10:00:00", "2026-11-29 11:00:00", "completed", "9.000"),
    Reservation(27, 9, 12, 4, "2026-11-22 12:00:00", "2026-11-22 13:00:00", "completed", "8.500"),
    Reservation(28, 6, 2, 6, "2026-10-20 10:00:00", "2026-10-20 11:00:00", "completed", "20.000"),
)

# reservation_id -> (payment status, method override or None for the user's default)
PAYMENT_STATUS = {16: "refunded", 25: "failed"}

REVIEWS: tuple[Review, ...] = (
    Review(6, 1, 5, "Hızlı CCS2 şarj, konum net.", "2026-11-23 12:00:00"),
    Review(7, 1, 4, "Öğle slotu rahattı.", "2026-11-24 14:00:00"),
    Review(8, 1, 5, "İstasyon temiz ve açıktı.", "2026-11-25 18:00:00"),
    Review(9, 1, 3, "Sabah girişte kısa kuyruk vardı.", "2026-11-26 11:00:00"),
    Review(10, 1, 4, "Akşam şarjı sorunsuz bitti.", "2026-11-27 20:00:00"),
    Review(6, 2, 4, "Kadıköy için uygun AC nokta.", "2026-11-23 19:00:00"),
    Review(13, 2, 2, "İptallerden sonra gelen şarj yavaştı.", "2026-11-24 16:00:00"),
    Review(14, 2, 5, "Pazar slotu boştu.", "2026-11-29 15:00:00"),
    Review(8, 2, 4, "Type2 nokta tarifesi makul.", "2026-11-29 13:00:00"),
    Review(9, 2, 3, "Öğle saati yoğundu.", "2026-11-22 15:00:00"),
    Review(13, 3, 5, "Levent DC beklettirmeden başladı.", "2026-11-26 19:00:00"),
    Review(15, 4, 4, "Kızılay konumu iş çıkışına uygun.", "2026-07-15 13:00:00"),
    Review(11, 3, 5, "CHAdeMO nokta çalışıyordu.", "2026-11-25 16:00:00"),
    Review(9, 4, 5, "Akşam DC şarjı düzgündü.", "2026-11-25 22:00:00"),
    Review(8, 6, 4, "Sahil istasyonu ferah.", "2026-11-27 14:00:00"),
    Review(7, 6, 3, "Sabah AC biraz yavaş.", "2026-11-28 11:00:00"),
)


def money(energy: Decimal, price: Decimal) -> Decimal:
    """Round energy times price to kuruş.

    Input: energy in kWh and price in TRY per kWh.
    Output: TRY amount with two decimal places.
    """
    return (energy * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def parse_dt(value: str) -> datetime:
    """Parse a seed timestamp.

    Input: 'YYYY-MM-DD HH:MM:SS'.
    Output: naive datetime.
    """
    return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")


def compatible(vehicle_connector: str, point_connector: str) -> bool:
    """Return True when the vehicle may use the charger.

    Input: connector names from the Milestone 2 list.
    Output: CCS2 may use CCS2 and Type2. CCS1 may use CCS1 and Type1.
    Every other pair must be an exact match.
    """
    if vehicle_connector == point_connector:
        return True
    if vehicle_connector == "CCS2" and point_connector == "Type2":
        return True
    if vehicle_connector == "CCS1" and point_connector == "Type1":
        return True
    return False


def sql_string(value: str) -> str:
    """Quote a SQL string literal.

    Input: raw text.
    Output: single-quoted text with quotes escaped.
    """
    return "'" + value.replace("'", "''") + "'"


def default_method(user_id: int) -> Method:
    """Return the user's default payment method.

    Input: user id.
    Output: the method whose is_default flag is true.
    """
    matches = [row for row in METHODS if row.user_id == user_id and row.is_default]
    if len(matches) != 1:
        raise AssertionError(f"user {user_id} does not have one default method")
    return matches[0]


def completed_rows() -> list[Reservation]:
    """Return completed reservations in primary-key order.

    Input: none. Reads RESERVATIONS.
    Output: rows that generate a session and a payment.
    """
    return [row for row in RESERVATIONS if row.status == "completed"]


def validate() -> None:
    """Reject a seed that would fail a CHECK, trigger, or demo query.

    Input: none. Reads the module tables.
    Output: none. Raises AssertionError on the first broken rule.
    """
    users = {row.user_id: row for row in USERS}
    stations = {row.station_id: row for row in STATIONS}
    points = {row.point_id: row for row in POINTS}
    vehicles = {row.vehicle_id: row for row in VEHICLES}

    assert len(users) == 15
    assert [row.user_id for row in USERS if row.role == "operator"] == [3, 4, 5]
    assert {op[1] for op in OPERATORS} == {3, 4, 5}

    locations = {(row.latitude, row.longitude) for row in STATIONS}
    assert len(locations) == len(STATIONS)

    for point in POINTS:
        assert point.station_id in stations

    for vehicle in VEHICLES:
        assert users[vehicle.user_id].role == "user"

    defaults: dict[int, int] = {}
    for method in METHODS:
        assert users[method.user_id].role == "user"
        if method.is_default:
            defaults[method.user_id] = defaults.get(method.user_id, 0) + 1
    assert all(count == 1 for count in defaults.values())

    for row in RESERVATIONS:
        start = parse_dt(row.start)
        end = parse_dt(row.end)
        assert end > start
        vehicle = vehicles[row.vehicle_id]
        point = points[row.point_id]
        station = stations[point.station_id]
        assert vehicle.user_id == row.user_id
        assert compatible(vehicle.connector_type, point.connector_type)
        assert point.status == "operational"
        assert station.status == "active"
        assert start.date() == end.date()
        assert start.time() >= time.fromisoformat(station.open_time)
        assert end.time() <= time.fromisoformat(station.close_time)
        if row.status == "completed":
            assert row.energy_kwh is not None
            energy = Decimal(row.energy_kwh)
            hours = Decimal(str((end - start).total_seconds())) / Decimal("3600")
            assert energy > 0
            assert energy <= Decimal(vehicle.battery_kwh)
            assert energy <= Decimal(point.power_kw) * hours + Decimal("0.001")
        else:
            assert row.energy_kwh is None

    for index, left in enumerate(RESERVATIONS):
        for right in RESERVATIONS[index + 1 :]:
            if left.point_id != right.point_id:
                continue
            assert not (
                parse_dt(left.start) < parse_dt(right.end)
                and parse_dt(left.end) > parse_dt(right.start)
            ), f"overlap {left.reservation_id} and {right.reservation_id}"

    for vehicle_id in {row.vehicle_id for row in RESERVATIONS}:
        rows = [row for row in RESERVATIONS if row.vehicle_id == vehicle_id]
        for index, left in enumerate(rows):
            for right in rows[index + 1 :]:
                assert not (
                    parse_dt(left.start) < parse_dt(right.end)
                    and parse_dt(left.end) > parse_dt(right.start)
                ), f"vehicle overlap {left.reservation_id}/{right.reservation_id}"

    hakan = [row for row in RESERVATIONS if row.user_id == 13]
    assert len(hakan) >= 5
    bad = sum(row.status in ("cancelled", "no_show") for row in hakan)
    assert bad / len(hakan) > Decimal("0.30")

    sessions = {row.reservation_id: row for row in completed_rows()}
    seen_pairs = set()
    for review in REVIEWS:
        pair = (review.user_id, review.station_id)
        assert pair not in seen_pairs
        seen_pairs.add(pair)
        assert 1 <= review.rating <= 5
        eligible = [
            row for row in sessions.values()
            if row.user_id == review.user_id
            and stations[points[row.point_id].station_id].station_id == review.station_id
        ]
        assert eligible, f"review without session {pair}"
        # The review may follow the first session and precede a later one.
        assert any(
            parse_dt(review.created_at) >= parse_dt(row.end) for row in eligible
        ), f"review before session {pair}"

    istanbul_counts: dict[int, int] = {}
    for review in REVIEWS:
        if stations[review.station_id].city == "İstanbul":
            istanbul_counts[review.station_id] = istanbul_counts.get(review.station_id, 0) + 1
    assert sum(count >= 5 for count in istanbul_counts.values()) >= 2

    dormant = []
    for user in USERS:
        if user.role != "user":
            continue
        recent = [
            row for row in RESERVATIONS
            if row.user_id == user.user_id and parse_dt(row.start) >= datetime(2026, 9, 23)
        ]
        if not recent:
            dormant.append(user.user_id)
    assert dormant == [12, 15]

    recent_sessions = [
        row for row in completed_rows() if parse_dt(row.start) >= datetime(2026, 11, 23)
    ]
    assert recent_sessions, "Q-02 would be empty on 22 Dec 2026"


def session_cost(row: Reservation) -> Decimal:
    """Compute the stored session cost.

    Input: a completed reservation.
    Output: energy times the point tariff, rounded to kuruş.
    """
    point = next(item for item in POINTS if item.point_id == row.point_id)
    return money(Decimal(row.energy_kwh or "0"), Decimal(point.price_per_kwh))


def write_seed_files() -> None:
    """Write sql/seed files from the validated tables.

    Input: none.
    Output: ten SQL files. Each header names the owner and the upload date.
    """
    validate()
    SEED_DIR.mkdir(parents=True, exist_ok=True)
    _write("01_user.sql", "Tufan Kaan İsli", _user_sql())
    _write("02_station_operator.sql", "Muhammed Eymen Aydın", _operator_sql())
    _write("03_charging_station.sql", "Muhammed Emin Adıyaman", _station_sql())
    _write("04_charging_point.sql", "Muhammed Emin Adıyaman", _point_sql())
    _write("05_vehicle.sql", "Tufan Kaan İsli", _vehicle_sql())
    _write("06_payment_method.sql", "Mert Arda Duran", _method_sql())
    _write("07_reservation.sql", "Tuna Yıldız", _reservation_sql())
    _write("08_charging_session.sql", "Tuna Yıldız", _session_sql())
    _write("09_payment.sql", "Mert Arda Duran", _payment_sql())
    _write("10_review.sql", "Muhammed Eymen Aydın", _review_sql())


def _write(name: str, owner: str, body: str) -> None:
    """Write one seed file with the standard header.

    Input: file name, owner, and INSERT text.
    Output: a UTF-8 SQL file under sql/seed.
    """
    header = (
        f"-- Sample rows for the meeting database. Password for every account: Test1234!\n"
        f"-- Owner: {owner}. Push this file to ABROAD on 1 Dec 2026.\n"
        f"-- Generated by scripts/seed_model.py. Do not edit the INSERT list by hand.\n\n"
    )
    (SEED_DIR / name).write_text(header + body + "\n", encoding="utf-8")


def _user_sql() -> str:
    """Build the User INSERT.

    Input: none.
    Output: one INSERT statement.
    """
    rows = []
    for row in USERS:
        phone = "NULL" if row.phone is None else sql_string(row.phone)
        rows.append(
            f"  ({row.user_id}, {sql_string(row.first_name)}, {sql_string(row.last_name)}, "
            f"{sql_string(row.email)}, {sql_string(PASSWORD_HASH)}, {phone}, "
            f"{sql_string(row.role)}, {row.balance}, TRUE, {sql_string(row.created_at)})"
        )
    return (
        "INSERT INTO `User`\n"
        "  (user_id, first_name, last_name, email, password_hash, phone, role, balance, is_active, created_at)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def _operator_sql() -> str:
    """Build the StationOperator INSERT.

    Input: none.
    Output: one INSERT statement.
    """
    rows = [
        f"  ({op_id}, {user_id}, {sql_string(name)}, {sql_string(tax)}, {sql_string(phone)})"
        for op_id, user_id, name, tax, phone in OPERATORS
    ]
    return (
        "INSERT INTO StationOperator\n"
        "  (operator_id, user_id, company_name, tax_no, contact_phone)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def _station_sql() -> str:
    """Build the ChargingStation INSERT.

    Input: none.
    Output: one INSERT statement.
    """
    rows = []
    for row in STATIONS:
        rows.append(
            f"  ({row.station_id}, {row.operator_id}, {sql_string(row.name)}, {sql_string(row.address)}, "
            f"{sql_string(row.city)}, {sql_string(row.district)}, {row.latitude}, {row.longitude}, "
            f"{sql_string(row.open_time)}, {sql_string(row.close_time)}, {sql_string(row.status)})"
        )
    return (
        "INSERT INTO ChargingStation\n"
        "  (station_id, operator_id, name, address, city, district, latitude, longitude, open_time, close_time, status)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def _point_sql() -> str:
    """Build the ChargingPoint INSERT.

    Input: none.
    Output: one INSERT statement.
    """
    rows = [
        f"  ({row.point_id}, {row.station_id}, {sql_string(row.point_no)}, {sql_string(row.connector_type)}, "
        f"{row.power_kw}, {row.price_per_kwh}, {sql_string(row.status)})"
        for row in POINTS
    ]
    return (
        "INSERT INTO ChargingPoint\n"
        "  (point_id, station_id, point_no, connector_type, power_kw, price_per_kwh, status)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def _vehicle_sql() -> str:
    """Build the Vehicle INSERT.

    Input: none.
    Output: one INSERT statement.
    """
    rows = [
        f"  ({row.vehicle_id}, {row.user_id}, {sql_string(row.plate)}, {sql_string(row.make)}, "
        f"{sql_string(row.model)}, {row.battery_kwh}, {sql_string(row.connector_type)})"
        for row in VEHICLES
    ]
    return (
        "INSERT INTO Vehicle\n"
        "  (vehicle_id, user_id, plate, make, model, battery_kwh, connector_type)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def _method_sql() -> str:
    """Build the PaymentMethod INSERT.

    Input: none.
    Output: one INSERT statement.
    """
    rows = []
    for row in METHODS:
        flag = "TRUE" if row.is_default else "FALSE"
        rows.append(
            f"  ({row.method_id}, {row.user_id}, {sql_string(row.type)}, {sql_string(row.label)}, "
            f"{sql_string(row.masked_ref)}, {flag})"
        )
    return (
        "INSERT INTO PaymentMethod\n"
        "  (method_id, user_id, type, label, masked_ref, is_default)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def _reservation_sql() -> str:
    """Build the Reservation INSERT.

    Input: none.
    Output: one INSERT statement.
    """
    rows = [
        f"  ({row.reservation_id}, {row.user_id}, {row.vehicle_id}, {row.point_id}, "
        f"{sql_string(row.start)}, {sql_string(row.end)}, {sql_string(row.status)})"
        for row in RESERVATIONS
    ]
    return (
        "INSERT INTO Reservation\n"
        "  (reservation_id, user_id, vehicle_id, point_id, start_time, end_time, status)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def _session_sql() -> str:
    """Build the ChargingSession INSERT for completed reservations.

    Input: none.
    Output: one INSERT statement. session_id follows completed reservation order.
    """
    rows = []
    for session_id, row in enumerate(completed_rows(), start=1):
        cost = session_cost(row)
        rows.append(
            f"  ({session_id}, {row.reservation_id}, {sql_string(row.start)}, {sql_string(row.end)}, "
            f"{row.energy_kwh}, {cost}, 'completed')"
        )
    return (
        "INSERT INTO ChargingSession\n"
        "  (session_id, reservation_id, start_time, end_time, energy_kwh, cost, status)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def _payment_sql() -> str:
    """Build the Payment INSERT. amount equals the session cost.

    Input: none.
    Output: one INSERT statement.
    """
    rows = []
    for session_id, row in enumerate(completed_rows(), start=1):
        status = PAYMENT_STATUS.get(row.reservation_id, "completed")
        method = default_method(row.user_id)
        cost = session_cost(row)
        invoice = f"INV-2026-{session_id:06d}"
        if status in ("completed", "refunded"):
            paid = sql_string((parse_dt(row.end) + timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M:%S"))
        else:
            paid = "NULL"
        rows.append(
            f"  ({session_id}, {session_id}, {method.method_id}, {cost}, "
            f"{sql_string(status)}, {sql_string(invoice)}, {paid})"
        )
    return (
        "INSERT INTO Payment\n"
        "  (payment_id, session_id, method_id, amount, status, invoice_no, paid_at)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def _review_sql() -> str:
    """Build the Review INSERT.

    Input: none.
    Output: one INSERT statement.
    """
    rows = [
        f"  ({index}, {row.user_id}, {row.station_id}, {row.rating}, "
        f"{sql_string(row.comment)}, {sql_string(row.created_at)})"
        for index, row in enumerate(REVIEWS, start=1)
    ]
    return (
        "INSERT INTO Review\n"
        "  (review_id, user_id, station_id, rating, comment, created_at)\n"
        "VALUES\n" + ",\n".join(rows) + ";"
    )


def main() -> None:
    """Validate the seed and write the SQL files.

    Input: none.
    Output: none. Exits with status 1 when a rule fails.
    """
    try:
        write_seed_files()
    except AssertionError as exc:
        print(f"seed rejected: {exc}", file=sys.stderr)
        sys.exit(1)
    print(f"wrote seed SQL to {SEED_DIR}")


if __name__ == "__main__":
    main()
