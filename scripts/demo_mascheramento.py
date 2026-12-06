import os

import psycopg
import yaml
from dotenv import load_dotenv
from psycopg.rows import dict_row

from masking.tecniche import applica

load_dotenv()

with open("config/classificazione.yaml") as f:
    regole = yaml.safe_load(f)["tabelle"]["clienti"]

with psycopg.connect(
    host="localhost",
    port=os.environ["SOURCE_PORT"],
    user=os.environ["SOURCE_USER"],
    password=os.environ["SOURCE_PASSWORD"],
    dbname=os.environ["SOURCE_DB"],
    row_factory=dict_row,
) as conn:
    righe = conn.execute("SELECT * FROM clienti ORDER BY id LIMIT 3").fetchall()

for riga in righe:
    print("-" * 70)
    for colonna, valore in riga.items():
        mascherato = applica(regole[colonna]["tecnica"], valore, colonna)
        print(f"{colonna:15} {str(valore):32} -> {mascherato}")
