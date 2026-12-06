import pytest
from cryptography.exceptions import InvalidTag

from backup import pq

DATA = b"-- PostgreSQL database dump\nCREATE TABLE customers (id int);\n" * 100


@pytest.fixture(scope="module")
def keys():
    return pq.generate_keypair()


def test_roundtrip(keys):
    public_key, secret_key = keys
    assert pq.decrypt(pq.encrypt(DATA, public_key), secret_key) == DATA


def test_ciphertext_does_not_contain_plaintext(keys):
    assert b"CREATE TABLE" not in pq.encrypt(DATA, keys[0])


def test_same_input_gives_different_output(keys):
    assert pq.encrypt(DATA, keys[0]) != pq.encrypt(DATA, keys[0])


def test_tampered_data_is_rejected(keys):
    blob = bytearray(pq.encrypt(DATA, keys[0]))
    blob[-20] ^= 0x01
    with pytest.raises(InvalidTag):
        pq.decrypt(bytes(blob), keys[1])


def test_tampered_header_is_rejected(keys):
    blob = bytearray(pq.encrypt(DATA, keys[0]))
    blob[10] ^= 0x01
    with pytest.raises(InvalidTag):
        pq.decrypt(bytes(blob), keys[1])


def test_wrong_secret_key_fails(keys):
    _, other_secret = pq.generate_keypair()
    with pytest.raises(InvalidTag):
        pq.decrypt(pq.encrypt(DATA, keys[0]), other_secret)


def test_not_a_backup_file(keys):
    with pytest.raises(ValueError):
        pq.decrypt(b"hello", keys[1])
