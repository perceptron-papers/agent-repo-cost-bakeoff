"""Money helpers. Three of the four functions here carry a seeded bug."""

from decimal import Decimal, InvalidOperation

from tabular.rates import DEFAULT_EXPONENT


def round_half_up(value):
    """Round a number to the nearest integer, halves away from zero.

    Seeded bug: uses Python's built-in round(), which rounds halves to
    even (banker's rounding), so round_half_up(2.5) returns 2.
    """
    return round(value)


def split_evenly(total_cents, n):
    """Split total_cents into n integer parts.

    Seeded bug: every part is total // n, so the remainder cents vanish
    and the parts can sum to less than total_cents.
    """
    if n <= 0:
        raise ValueError("n must be positive")
    return [total_cents // n] * n


def parse_price(text):
    """Parse a price string like "$1,234.56" into integer cents.

    Seeded bug: strips the currency symbol but not the thousands
    separator, so any price of $1,000 or more raises InvalidOperation.
    """
    cleaned = text.strip().lstrip("$").strip()
    try:
        return int(Decimal(cleaned) * (10 ** DEFAULT_EXPONENT))
    except InvalidOperation as exc:
        raise ValueError(f"cannot parse price: {text!r}") from exc
