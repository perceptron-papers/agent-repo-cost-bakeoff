"""Date helpers. add_business_days carries a seeded bug."""

from datetime import timedelta


def add_business_days(start, n):
    """Return the date n business days after start (start not counted).

    Business days are Monday to Friday. Seeded bug: adds n calendar days
    and then pushes a weekend landing forward to Monday, which
    undercounts any span that crosses a weekend in the middle.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    result = start + timedelta(days=n)
    while result.weekday() >= 5:
        result += timedelta(days=1)
    return result
