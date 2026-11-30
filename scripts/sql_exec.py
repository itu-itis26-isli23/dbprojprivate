"""Execute raw SQL files against MySQL.

The loader used by scripts/init_db.py. Ordinary scripts are split on
semicolons that sit outside quotes and comments. Trigger and procedure
files are sent as one server command so the semicolons inside BEGIN/END
stay part of the routine body.
"""

from __future__ import annotations

import re
from pathlib import Path


def iter_statements(sql: str) -> list[str]:
    """Split a SQL script into individual statements.

    Input: full script text. Semicolons inside quotes or comments are kept.
    Output: statement strings with the trailing semicolon removed. Comment-only
    chunks are dropped.
    """
    statements: list[str] = []
    buf: list[str] = []
    i = 0
    length = len(sql)
    in_single = False
    in_double = False
    in_line = False
    in_block = False

    while i < length:
        ch = sql[i]
        nxt = sql[i + 1] if i + 1 < length else ""

        if in_line:
            buf.append(ch)
            if ch == "\n":
                in_line = False
            i += 1
            continue

        if in_block:
            buf.append(ch)
            if ch == "*" and nxt == "/":
                buf.append(nxt)
                i += 2
                in_block = False
                continue
            i += 1
            continue

        if in_single:
            buf.append(ch)
            if ch == "'" and nxt == "'":
                buf.append(nxt)
                i += 2
                continue
            if ch == "'":
                in_single = False
            i += 1
            continue

        if in_double:
            buf.append(ch)
            if ch == '"' and nxt == '"':
                buf.append(nxt)
                i += 2
                continue
            if ch == '"':
                in_double = False
            i += 1
            continue

        if ch == "-" and nxt == "-":
            in_line = True
            buf.append(ch)
            i += 1
            continue
        if ch == "/" and nxt == "*":
            in_block = True
            buf.append(ch)
            i += 1
            continue
        if ch == "'":
            in_single = True
            buf.append(ch)
            i += 1
            continue
        if ch == '"':
            in_double = True
            buf.append(ch)
            i += 1
            continue
        if ch == ";":
            statement = "".join(buf).strip()
            if _has_code(statement):
                statements.append(statement)
            buf = []
            i += 1
            continue

        buf.append(ch)
        i += 1

    tail = "".join(buf).strip()
    if _has_code(tail):
        statements.append(tail)
    return statements


def _has_code(statement: str) -> bool:
    """Return True when a chunk still contains SQL after comments are removed.

    Input: one candidate statement.
    Output: False for empty text and comment-only text.
    """
    without_block = re.sub(r"/\*.*?\*/", "", statement, flags=re.S)
    lines = []
    for line in without_block.splitlines():
        if "--" in line:
            line = line[: line.index("--")]
        if line.strip():
            lines.append(line)
    return bool("".join(lines).strip())


def execute_statements(connection, sql: str) -> None:
    """Run every top-level statement in a script.

    Input: an open mysql.connector connection and script text.
    Output: none. Each statement is executed in order.
    """
    cursor = connection.cursor()
    try:
        for statement in iter_statements(sql):
            # mysql.connector splits on semicolons. These statements have none.
            cursor.execute(statement)
            while cursor.nextset():
                pass
    finally:
        cursor.close()


def execute_routine(connection, sql: str) -> None:
    """Create one procedure or trigger.

    Input: connection and a file that contains a single CREATE routine.
    The DROP runs first so init_db.py can be repeated.
    Output: none.
    """
    match = re.search(
        r"CREATE\s+(TRIGGER|PROCEDURE)\s+`?(\w+)`?",
        sql,
        flags=re.IGNORECASE,
    )
    if match is None:
        raise ValueError("Routine file has no CREATE TRIGGER or CREATE PROCEDURE")

    kind = match.group(1).upper()
    name = match.group(2)
    cursor = connection.cursor()
    try:
        # Drop the previous definition. Input is the routine name from the file.
        cursor.execute(f"DROP {kind} IF EXISTS `{name}`")
    finally:
        cursor.close()

    # Send the CREATE as one command. Internal semicolons belong to the body.
    connection.cmd_query(sql)
    if getattr(connection, "unread_result", False):
        connection.get_rows()


def load_env(path: Path) -> dict[str, str]:
    """Read a simple KEY=VALUE file.

    Input: path to .env. Blank lines and # comments are ignored.
    Output: a dict of string settings. Raises FileNotFoundError when the file is missing.
    """
    if not path.is_file():
        raise FileNotFoundError(f"Missing {path}. Copy .env.example to .env first.")
    values: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def load_sql_file(connection, path: Path, routine: bool = False) -> None:
    """Load one .sql file.

    Input: connection, path, and whether the file is a routine.
    Output: none.
    """
    sql = path.read_text(encoding="utf-8")
    if routine:
        execute_routine(connection, sql)
    else:
        execute_statements(connection, sql)
