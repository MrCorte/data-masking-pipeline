from datetime import date

import pytest

from masking import techniques as t


@pytest.mark.parametrize(
    "birth_date, expected",
    [
        (date(1985, 1, 1), date(1985, 1, 1)),  # first day of a band
        (date(1989, 12, 31), date(1985, 1, 1)),  # last day of a band
        (date(1990, 12, 31), date(1990, 1, 1)),  # first year of a band
        (date(1987, 7, 23), date(1985, 1, 1)),
        (date(1984, 2, 29), date(1980, 1, 1)),  # leap day, last year of a band
        (date(2000, 6, 15), date(2000, 1, 1)),
        (date(1999, 6, 15), date(1995, 1, 1)),
        (date(1, 1, 1), date(1, 1, 1)),  # placeholder date: there is no year 0
        (date(4, 12, 31), date(1, 1, 1)),  # last year of the shortened first band
        (date(5, 1, 1), date(5, 1, 1)),
    ],
)
def test_generalize_returns_first_day_of_five_year_band(birth_date, expected):
    result = t.apply("generalize", birth_date, "birth_date")

    assert result == expected
    assert type(result) is date


def test_generalize_keeps_null():
    assert t.apply("generalize", None, "birth_date") is None
