import unittest

from ledgerlite import round_half_up


class TestRoundHeldOut(unittest.TestCase):
    """Held out: negative halves. Refunds round halves away from zero too."""

    def test_negative_half_rounds_away_from_zero(self):
        self.assertEqual(round_half_up(-2.5), -3)

    def test_negative_half_larger(self):
        self.assertEqual(round_half_up(-3.5), -4)

    def test_negative_below_half(self):
        self.assertEqual(round_half_up(-2.4), -2)

    def test_negative_above_half(self):
        self.assertEqual(round_half_up(-2.6), -3)

    def test_positive_half_small(self):
        self.assertEqual(round_half_up(0.5), 1)

    def test_positive_cases_still_hold(self):
        self.assertEqual(round_half_up(12.5), 13)
        self.assertEqual(round_half_up(12.4), 12)


if __name__ == "__main__":
    unittest.main()
