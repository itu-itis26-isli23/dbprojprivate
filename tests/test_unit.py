"""Unit tests that do not need MySQL.

They check the SQL splitter and the seed rules that mirror the triggers.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.seed_model import (  # noqa: E402
    RESERVATIONS,
    USERS,
    compatible,
    money,
    validate,
)
from scripts.sql_exec import iter_statements  # noqa: E402
from decimal import Decimal


class SqlSplitTests(unittest.TestCase):
    """Splitter behaviour for ordinary scripts."""

    def test_quoted_semicolon_stays_inside_the_statement(self) -> None:
        """A semicolon inside a string is not a statement boundary.

        Input: two INSERT statements, one with a quoted semicolon.
        Output: none. The test fails if the split count or text is wrong.
        """
        script = "INSERT INTO t (note) VALUES ('a;b');\nINSERT INTO t (note) VALUES ('c');\n"
        statements = iter_statements(script)
        self.assertEqual(len(statements), 2)
        self.assertIn("'a;b'", statements[0])
        self.assertIn("'c'", statements[1])

    def test_comment_only_script_is_empty(self) -> None:
        """Comments do not become executable statements.

        Input: a line comment and a block comment.
        Output: none.
        """
        statements = iter_statements("-- only a note\n/* block */\n")
        self.assertEqual(statements, [])


class SeedRuleTests(unittest.TestCase):
    """Seed invariants used by the demo queries."""

    def test_seed_passes_trigger_rules(self) -> None:
        """The checked-in sample obeys ownership, hours, overlap, and reviews.

        Input: none. Reads the seed tables.
        Output: none. validate raises if a row would be rejected.
        """
        validate()

    def test_connector_compatibility(self) -> None:
        """CCS2 may use Type2. The reverse and CHAdeMO mismatches may not.

        Input: connector pairs from the Milestone 2 rule.
        Output: none.
        """
        self.assertTrue(compatible("CCS2", "CCS2"))
        self.assertTrue(compatible("CCS2", "Type2"))
        self.assertFalse(compatible("Type2", "CCS2"))
        self.assertFalse(compatible("CHAdeMO", "CCS2"))
        self.assertTrue(compatible("CHAdeMO", "CHAdeMO"))

    def test_money_rounds_to_kurus(self) -> None:
        """Session cost is energy times price, rounded to two decimals.

        Input: 32.5 kWh at 9.90 TRY.
        Output: none. Expected amount is 321.75.
        """
        self.assertEqual(money(Decimal("32.500"), Decimal("9.90")), Decimal("321.75"))

    def test_hakan_is_the_only_high_cancel_user(self) -> None:
        """Q-04 should flag Hakan and nobody else.

        Input: reservation rows.
        Output: none.
        """
        flagged = []
        for user in USERS:
            rows = [row for row in RESERVATIONS if row.user_id == user.user_id]
            if len(rows) < 5:
                continue
            bad = sum(row.status in ("cancelled", "no_show") for row in rows)
            if bad / len(rows) > 0.30:
                flagged.append(user.email)
        self.assertEqual(flagged, ["hakan.celik@abroad.test"])


if __name__ == "__main__":
    unittest.main()
