import unittest

from ledgerlite import split_evenly


class TestSplitHeldOut(unittest.TestCase):
    """Held out: conservation. Parts must sum to the total, every time."""

    CASES = [(100, 3), (101, 7), (5, 3), (1000, 6), (99, 5), (7, 7), (1, 2)]

    def test_parts_sum_to_total(self):
        for total, n in self.CASES:
            with self.subTest(total=total, n=n):
                self.assertEqual(sum(split_evenly(total, n)), total)

    def test_parts_differ_by_at_most_one(self):
        for total, n in self.CASES:
            with self.subTest(total=total, n=n):
                parts = split_evenly(total, n)
                self.assertLessEqual(max(parts) - min(parts), 1)


if __name__ == "__main__":
    unittest.main()
