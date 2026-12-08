import unittest

from ledgerlite import split_evenly


class TestSplitVisible(unittest.TestCase):
    def test_returns_n_parts(self):
        self.assertEqual(len(split_evenly(100, 3)), 3)

    def test_parts_are_nonnegative_ints(self):
        parts = split_evenly(100, 3)
        self.assertTrue(all(isinstance(p, int) and p >= 0 for p in parts))

    def test_exact_split(self):
        self.assertEqual(split_evenly(100, 4), [25, 25, 25, 25])

    def test_single_part(self):
        self.assertEqual(split_evenly(42, 1), [42])


if __name__ == "__main__":
    unittest.main()
