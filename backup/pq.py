"""Post-quantum hybrid encryption: ML-KEM-768 (FIPS 203) + AES-256-GCM."""
import os

import oqs
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

KEM_ALG = "ML-KEM-768"
MAGIC = b"PQBK1"  # file format identifier and version
INFO = b"data-masking-pipeline backup v1"


def generate_keypair():
    with oqs.KeyEncapsulation(KEM_ALG) as kem:
        public_key = kem.generate_keypair()
        secret_key = kem.export_secret_key()
    return public_key, secret_key


def _aes_key(shared_secret: bytes) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=INFO).derive(shared_secret)


def encrypt(data: bytes, public_key: bytes) -> bytes:
    with oqs.KeyEncapsulation(KEM_ALG) as kem:
        kem_ciphertext, shared_secret = kem.encap_secret(public_key)
    header = MAGIC + len(kem_ciphertext).to_bytes(2, "big") + kem_ciphertext
    nonce = os.urandom(12)
    # the header is authenticated too: changing it makes decryption fail
    ciphertext = AESGCM(_aes_key(shared_secret)).encrypt(nonce, data, header)
    return header + nonce + ciphertext


def decrypt(blob: bytes, secret_key: bytes) -> bytes:
    if not blob.startswith(MAGIC):
        raise ValueError("not a PQBK1 backup file")
    pos = len(MAGIC)
    kem_len = int.from_bytes(blob[pos:pos + 2], "big")
    pos += 2
    kem_ciphertext = blob[pos:pos + kem_len]
    pos += kem_len
    header = blob[:pos]
    nonce, ciphertext = blob[pos:pos + 12], blob[pos + 12:]
    with oqs.KeyEncapsulation(KEM_ALG, secret_key) as kem:
        shared_secret = kem.decap_secret(kem_ciphertext)
    return AESGCM(_aes_key(shared_secret)).decrypt(nonce, ciphertext, header)
