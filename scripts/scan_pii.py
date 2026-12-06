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
    "codice_fiscale": re.compile(r"^[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]$", re.I),
    "iban": re.compile(r"^IT\d{2}[A-Z]\d{10}[0-9A-Z]{12}$", re.I),
    "telefono": re.compile(r"^\+?[\d\s\-()]{8,}$"),
}
NAME_HINTS = ("nome", "cognome", "mail", "telefono", "cellulare",
              "fiscale", "iban", "indirizzo", "nascita")


def main():
    with open("config/classificazione.yaml") as f:
        config = yaml.safe_load(f)["tabelle"]

    problemi = 0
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
        for tabella, colonna, tipo in cur.fetchall():
            indizi = []
            if any(h in colonna.lower() for h in NAME_HINTS):
                indizi.append("nome della colonna")
            if tipo in ("text", "character varying"):
                cur.execute(
                    sql.SQL("SELECT {c} FROM {t} WHERE {c} IS NOT NULL LIMIT 100").format(
                        c=sql.Identifier(colonna), t=sql.Identifier(tabella)
                    )
                )
                valori = [r[0] for r in cur.fetchall()]
                for nome, regex in PATTERNS.items():
                    if valori and sum(bool(regex.match(v)) for v in valori) / len(valori) >= 0.8:
                        indizi.append(f"valori tipo {nome}")

            regola = config.get(tabella, {}).get(colonna)
            if regola is None:
                print(f"[NON CLASSIFICATA] {tabella}.{colonna} {indizi}")
                problemi += 1
            elif indizi and regola["livello"] in ("nessuno", "basso"):
                print(f"[SOSPETTA] {tabella}.{colonna} è '{regola['livello']}' ma: {', '.join(indizi)}")
                problemi += 1
            else:
                print(f"[OK] {tabella}.{colonna}: {regola['livello']} -> {regola['tecnica']}")

    sys.exit(1 if problemi else 0)


if __name__ == "__main__":
    main()
