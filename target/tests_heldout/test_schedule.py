import unittest
from datetime import date

from ledgerlite import add_business_days


class TestScheduleHeldOut(unittest.TestCase):
    """Held out: spans that cross a weekend in the middle."""

    def test_friday_plus_two_is_tuesday(self):
        # Friday 2026-01-02: Mon 5th is 1, Tue 6th is 2.
        self.assertEqual(add_business_days(date(2026, 1, 2), 2), date(2026, 1, 6))

    def test_thursday_plus_three_is_tuesday(self):
        # Thursday 2026-01-01: Fri 2nd, Mon 5th, Tue 6th.
        self.assertEqual(add_business_days(date(2026, 1, 1), 3), date(2026, 1, 6))

    def test_full_week(self):
        # Monday 2026-01-05 + 5 business days = Monday 2026-01-12.
        self.assertEqual(add_business_days(date(2026, 1, 5), 5), date(2026, 1, 12))

    def test_two_weeks(self):
        self.assertEqual(add_business_days(date(2026, 1, 5), 10), date(2026, 1, 19))

    def test_wednesday_plus_four_is_tuesday(self):
        # Wednesday 2026-01-07: Thu, Fri, Mon, Tue 13th.
        self.assertEqual(add_business_days(date(2026, 1, 7), 4), date(2026, 1, 13))


if __name__ == "__main__":
    unittest.main()
