import pytest

from masking import techniques as t


@pytest.mark.parametrize("length", [0, 1, 4, 6, 7, 11])
def test_truncate_masks_short_values_entirely(length):
    value = "AB123456789"[:length]
    assert t.truncate(value, "iban") == "*" * length
