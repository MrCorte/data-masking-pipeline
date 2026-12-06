import sys
from pathlib import Path

from backup.pq import decrypt

if len(sys.argv) != 3:
    raise SystemExit("usage: python -m scripts.pq_restore <backup.pqbk> <output.sql>")

blob = Path(sys.argv[1]).read_bytes()
secret_key = Path("keys/backup.key").read_bytes()
Path(sys.argv[2]).write_bytes(decrypt(blob, secret_key))
print(f"Decrypted to {sys.argv[2]}")
