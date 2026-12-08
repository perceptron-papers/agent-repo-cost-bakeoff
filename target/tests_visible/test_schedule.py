import unittest
from datetime import date

from ledgerlite import add_business_days


class TestScheduleVisible(unittest.TestCase):
    def test_next_day_midweek(self):
        # Monday 2026-01-05 + 1 business day = Tuesday.
        self.assertEqual(add_business_days(date(2026, 1, 5), 1), date(2026, 1, 6))

    def test_friday_plus_one_is_monday(self):
        # Friday 2026-01-02 + 1 business day = Monday 2026-01-05.
        self.assertEqual(add_business_days(date(2026, 1, 2), 1), date(2026, 1, 5))

    def test_zero_days(self):
        self.assertEqual(add_business_days(date(2026, 1, 5), 0), date(2026, 1, 5))


if __name__ == "__main__":
    unittest.main()
