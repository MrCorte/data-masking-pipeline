import os

import psycopg
import yaml
from dotenv import load_dotenv
from psycopg.rows import dict_row

from masking.techniques import apply

load_dotenv()

with open("config/classification.yaml") as f:
    rules = yaml.safe_load(f)["tables"]["customers"]

with psycopg.connect(
    host="localhost",
    port=os.environ["SOURCE_PORT"],
    user=os.environ["SOURCE_USER"],
    password=os.environ["SOURCE_PASSWORD"],
    dbname=os.environ["SOURCE_DB"],
    row_factory=dict_row,
) as conn:
    rows = conn.execute("SELECT * FROM customers ORDER BY id LIMIT 3").fetchall()

for row in rows:
    print("-" * 70)
    for column, value in row.items():
        masked = apply(rules[column]["technique"], value, column)
        print(f"{column:15} {str(value):32} -> {masked}")
