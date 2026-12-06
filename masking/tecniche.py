import hashlib
import hmac
import os
from datetime import date

from faker import Faker

_fake = Faker("it_IT")


def _chiave() -> bytes:
    chiave = os.environ.get("MASKING_KEY")
    if not chiave:
        raise RuntimeError("MASKING_KEY non impostata: mettila nel file .env")
    return bytes.fromhex(chiave)


def _hmac(valore: str) -> str:
    return hmac.new(_chiave(), str(valore).encode(), hashlib.sha256).hexdigest()


def mantieni(valore, colonna):
    return valore


def pseudonimo(valore, colonna):
    if valore is None:
        return None
    h = _hmac(valore)[:16]
    if colonna == "email":
        return f"utente_{h}@example.invalid"
    return h


GENERATORI = {
    "nome": lambda f: f.first_name(),
    "cognome": lambda f: f.last_name(),
    "telefono": lambda f: f.phone_number(),
    "cellulare": lambda f: f.phone_number(),
}


def falso(valore, colonna):
    if valore is None:
        return None
    # seme ricavato dall'HMAC: stesso valore originale -> stesso valore finto
    _fake.seed_instance(int(_hmac(valore)[:16], 16))
    return GENERATORI[colonna](_fake)


def tronca(valore, colonna):
    if valore is None:
        return None
    return valore[:2] + "*" * (len(valore) - 6) + valore[-4:]


def generalizza(valore, colonna):
    if valore is None:
        return None
    return date(valore.year, 1, 1)


TECNICHE = {
    "mantieni": mantieni,
    "hmac": pseudonimo,
    "falso": falso,
    "tronca": tronca,
    "generalizza": generalizza,
}


def applica(tecnica, valore, colonna):
    return TECNICHE[tecnica](valore, colonna)
