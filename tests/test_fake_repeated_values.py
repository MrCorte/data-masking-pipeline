import hashlib
import hmac

import pytest
from faker import Faker

from masking import techniques as t

KEY_A = "aa" * 32
KEY_B = "bb" * 32

METHODS = {
    "first_name": "first_name",
    "last_name": "last_name",
    "phone": "phone_number",
    "mobile": "phone_number",
}
VALUES = ["Mario", "Rossi", "Nicolò", "D'Angelo", "", "+39 02 1234567"]


@pytest.fixture(autouse=True)
def masking_key(monkeypatch):
    monkeypatch.setenv("MASKING_KEY", KEY_A)


def expected(value, column, key):
    """The definition of `fake`, recomputed from scratch with a separate Faker."""
    digest = hmac.new(bytes.fromhex(key), value.encode(), hashlib.sha256).hexdigest()
    generator = Faker("it_IT")
    generator.seed_instance(int(digest[:16], 16))
    return getattr(generator, METHODS[column])()


@pytest.mark.parametrize("column", METHODS)
def test_repeated_values_match_the_definition(column):
    want = [expected(v, column, KEY_A) for v in VALUES]
    for _ in range(3):
        assert [t.fake(v, column) for v in VALUES] == want


def test_same_value_in_different_columns_is_not_mixed_up():
    for _ in range(2):
        for column in METHODS:
            assert t.fake("Rossi", column) == expected("Rossi", column, KEY_A)


def test_key_change_applies_immediately(monkeypatch):
    first = t.fake("Mario", "first_name")
    assert t.fake("Mario", "first_name") == first

    monkeypatch.setenv("MASKING_KEY", KEY_B)
    second = t.fake("Mario", "first_name")
    assert second == expected("Mario", "first_name", KEY_B)
    assert second != first

    monkeypatch.setenv("MASKING_KEY", KEY_A)
    assert t.fake("Mario", "first_name") == first


def test_missing_key_fails_even_for_a_repeated_value(monkeypatch):
    t.fake("Mario", "first_name")
    monkeypatch.delenv("MASKING_KEY")
    with pytest.raises(RuntimeError):
        t.fake("Mario", "first_name")


def test_memory_does_not_grow_with_distinct_values():
    limit = t._generate.cache_info().maxsize
    assert limit is not None
    for i in range(limit + 500):
        t.fake(f"+39 {i}", "phone")
    assert t._generate.cache_info().currsize == limit
