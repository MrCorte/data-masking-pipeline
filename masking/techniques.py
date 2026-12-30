import hashlib
import hmac
import os
from datetime import date

from faker import Faker

_fake = Faker("it_IT")


def _key() -> bytes:
    key = os.environ.get("MASKING_KEY")
    if not key:
        raise RuntimeError("MASKING_KEY is not set: put it in the .env file")
    return bytes.fromhex(key)


def _hmac(value: str) -> str:
    return hmac.new(_key(), str(value).encode(), hashlib.sha256).hexdigest()


def keep(value, column):
    return value


def pseudonym(value, column):
    if value is None:
        return None
    h = _hmac(value)[:16]
    if column == "email":
        return f"user_{h}@example.invalid"
    return h


GENERATORS = {
    "first_name": lambda f: f.first_name(),
    "last_name": lambda f: f.last_name(),
    "phone": lambda f: f.phone_number(),
    "mobile": lambda f: f.phone_number(),
}


def fake(value, column):
    if value is None:
        return None
    # seed derived from the HMAC: same original value -> same fake value
    _fake.seed_instance(int(_hmac(value)[:16], 16))
    return GENERATORS[column](_fake)


def truncate(value, column):
    if value is None:
        return None
    if len(value) < 12:
        return "*" * len(value)
    return value[:2] + "*" * (len(value) - 6) + value[-4:]


def generalize(value, column):
    if value is None:
        return None
    return date(value.year, 1, 1)


TECHNIQUES = {
    "keep": keep,
    "hmac": pseudonym,
    "fake": fake,
    "truncate": truncate,
    "generalize": generalize,
}


def apply(technique, value, column):
    return TECHNIQUES[technique](value, column)
