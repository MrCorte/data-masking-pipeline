import os
from pathlib import Path

from backup.pq import generate_keypair

KEYS = Path("keys")
KEYS.mkdir(exist_ok=True)
public_path, secret_path = KEYS / "backup.pub", KEYS / "backup.key"

if secret_path.exists():
    raise SystemExit(f"{secret_path} already exists: refusing to overwrite it")

public_key, secret_key = generate_keypair()
public_path.write_bytes(public_key)
# create the private key readable only by you (permissions 600)
fd = os.open(secret_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, "wb") as f:
    f.write(secret_key)
print(f"Public key:  {public_path} ({len(public_key)} bytes), used to encrypt")
print(f"Private key: {secret_path} ({len(secret_key)} bytes), used to decrypt: keep it safe")
