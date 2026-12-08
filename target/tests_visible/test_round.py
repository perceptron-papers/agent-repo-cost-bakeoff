import unittest

from ledgerlite import round_half_up


class TestRoundVisible(unittest.TestCase):
    def test_half_rounds_up(self):
        self.assertEqual(round_half_up(2.5), 3)

    def test_half_rounds_up_larger(self):
        self.assertEqual(round_half_up(3.5), 4)

    def test_below_half_rounds_down(self):
        self.assertEqual(round_half_up(2.4), 2)

    def test_above_half_rounds_up(self):
        self.assertEqual(round_half_up(2.6), 3)

    def test_whole_number_unchanged(self):
        self.assertEqual(round_half_up(7.0), 7)


if __name__ == "__main__":
    unittest.main()
