import unittest

from ledgerlite import parse_price


class TestParseHeldOut(unittest.TestCase):
    """Held out: prices whose cent value is not exact in binary float."""

    def test_twenty_nine_cents(self):
        self.assertEqual(parse_price("$0.29"), 29)

    def test_nineteen_ninety_nine(self):
        self.assertEqual(parse_price("$19.99"), 1999)

    def test_eight_fifty_eight(self):
        self.assertEqual(parse_price("$8.58"), 858)

    def test_large_with_separator(self):
        self.assertEqual(parse_price("$12,345.67"), 1234567)

    def test_one_cent(self):
        self.assertEqual(parse_price("$0.01"), 1)


if __name__ == "__main__":
    unittest.main()
