import os
import re
import sys
import psycopg
import yaml
from psycopg import sql
from dotenv import load_dotenv

load_dotenv()

PATTERNS = {
    "email": re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.I),
    "tax_code": re.compile(r"^[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]$", re.I),
    "iban": re.compile(r"^IT\d{2}[A-Z]\d{10}[0-9A-Z]{12}$", re.I),
    "phone": re.compile(r"^\+?[\d\s\-()]{8,}$"),
}
NAME_HINTS = ("name", "mail", "phone", "mobile",
              "tax", "iban", "address", "birth")


def main():
    with open("config/classification.yaml") as f:
        config = yaml.safe_load(f)["tables"]

    problems = 0
    with psycopg.connect(
        host="localhost",
        port=os.environ["SOURCE_PORT"],
        user=os.environ["SOURCE_USER"],
        password=os.environ["SOURCE_PASSWORD"],
        dbname=os.environ["SOURCE_DB"],
    ) as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT table_name, column_name, data_type "
            "FROM information_schema.columns "
            "WHERE table_schema = 'public' "
            "ORDER BY table_name, ordinal_position"
        )
        for table, column, dtype in cur.fetchall():
            hints = []
            if any(h in column.lower() for h in NAME_HINTS):
                hints.append("column name")
            if dtype in ("text", "character varying"):
                cur.execute(
                    sql.SQL("SELECT {c} FROM {t} WHERE {c} IS NOT NULL LIMIT 100").format(
                        c=sql.Identifier(column), t=sql.Identifier(table)
                    )
                )
                values = [r[0] for r in cur.fetchall()]
                for name, regex in PATTERNS.items():
                    if values and sum(bool(regex.match(v)) for v in values) / len(values) >= 0.8:
                        hints.append(f"values look like {name}")

            rule = config.get(table, {}).get(column)
            if rule is None:
                print(f"[UNCLASSIFIED] {table}.{column} {hints}")
                problems += 1
            elif hints and rule["level"] in ("none", "low"):
                print(f"[SUSPICIOUS] {table}.{column} is '{rule['level']}' but: {', '.join(hints)}")
                problems += 1
            else:
                print(f"[OK] {table}.{column}: {rule['level']} -> {rule['technique']}")

    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
