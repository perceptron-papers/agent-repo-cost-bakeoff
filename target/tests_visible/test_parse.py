import unittest

from ledgerlite import parse_price


class TestParseVisible(unittest.TestCase):
    def test_plain_price(self):
        self.assertEqual(parse_price("$12.00"), 1200)

    def test_thousands_separator(self):
        self.assertEqual(parse_price("$1,234.56"), 123456)

    def test_no_symbol(self):
        self.assertEqual(parse_price("9.99"), 999)


if __name__ == "__main__":
    unittest.main()
