"""Checks for the SQL splitter. No database is required."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.sql_exec import iter_statements


def test_split_keeps_text_and_drops_comments() -> None:
    """Split three statements and ignore a comment-only tail.

    Input: a short script with a quoted semicolon and a line comment.
    Output: none. Raises AssertionError when the split is wrong.
    """
    script = """
    -- header
    INSERT INTO t (note) VALUES ('a;b');
    INSERT INTO t (note) VALUES ('c');
    -- trailing note
    """
    statements = iter_statements(script)
    assert len(statements) == 2
    assert "'a;b'" in statements[0]
    assert "'c'" in statements[1]


def test_seed_model_accepts_rows() -> None:
    """Regenerate the seed and require the known demo outcomes.

    Input: none.
    Output: none. The seed files are rewritten when the rules pass.
    """
    from scripts.seed_model import USERS, validate, write_seed_files

    validate()
    write_seed_files()
    assert any(user.email == "hakan.celik@abroad.test" for user in USERS)


if __name__ == "__main__":
    test_split_keeps_text_and_drops_comments()
    test_seed_model_accepts_rows()
    print("sql split and seed checks passed")
