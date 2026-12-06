import os
import subprocess
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from backup.pq import encrypt

load_dotenv()

dump = subprocess.run(
    ["docker", "compose", "exec", "-T", "db_source",
     "pg_dump", "-U", os.environ["SOURCE_USER"], os.environ["SOURCE_DB"]],
    capture_output=True, check=True,
).stdout

public_key = Path("keys/backup.pub").read_bytes()  # only the PUBLIC key is needed here
out = Path("backups") / f"{os.environ['SOURCE_DB']}-{datetime.now():%Y%m%d-%H%M%S}.pqbk"
out.parent.mkdir(exist_ok=True)
out.write_bytes(encrypt(dump, public_key))
print(f"Encrypted backup: {out} ({len(dump)} bytes of SQL)")
