from datetime import date

import pytest

from masking import techniques as t

KEY_A = "aa" * 32
KEY_B = "bb" * 32


@pytest.fixture(autouse=True)
def masking_key(monkeypatch):
    monkeypatch.setenv("MASKING_KEY", KEY_A)


def test_hmac_is_deterministic():
    assert t.pseudonym("mario@rossi.it", "email") == t.pseudonym("mario@rossi.it", "email")


def test_hmac_depends_on_key(monkeypatch):
    first = t.pseudonym("RSSMRA80A01H501U", "tax_code")
    monkeypatch.setenv("MASKING_KEY", KEY_B)
    assert t.pseudonym("RSSMRA80A01H501U", "tax_code") != first


def test_masked_email_cannot_be_delivered():
    assert t.pseudonym("mario@rossi.it", "email").endswith("@example.invalid")


def test_fake_is_consistent():
    assert t.fake("Mario", "first_name") == t.fake("Mario", "first_name")


def test_truncate_keeps_only_last_four():
    iban = "IT60X0542811101000000123456"
    masked = t.truncate(iban, "iban")
    assert masked.startswith("IT") and masked.endswith("3456")
    assert len(masked) == len(iban)
    assert "0542811101" not in masked


def test_generalize_keeps_only_year():
    assert t.generalize(date(1985, 7, 23), "birth_date") == date(1985, 1, 1)


@pytest.mark.parametrize("technique", ["hmac", "fake", "truncate", "generalize"])
def test_none_stays_none(technique):
    assert t.apply(technique, None, "first_name") is None


def test_missing_key_fails_loudly(monkeypatch):
    monkeypatch.delenv("MASKING_KEY")
    with pytest.raises(RuntimeError):
        t.pseudonym("x", "email")
