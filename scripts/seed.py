import os
import random
import psycopg
from dotenv import load_dotenv
from faker import Faker

load_dotenv()
fake = Faker("it_IT")
Faker.seed(42)
random.seed(42)

with psycopg.connect(
    host="localhost",
    port=os.environ["SOURCE_PORT"],
    user=os.environ["SOURCE_USER"],
    password=os.environ["SOURCE_PASSWORD"],
    dbname=os.environ["SOURCE_DB"],
) as conn, conn.cursor() as cur:
    cur.execute("""
        DROP TABLE IF EXISTS ordini, clienti;
        CREATE TABLE clienti (
            id SERIAL PRIMARY KEY,
            nome TEXT, cognome TEXT, email TEXT,
            codice_fiscale TEXT, telefono TEXT, iban TEXT,
            data_nascita DATE, citta TEXT
        );
        CREATE TABLE ordini (
            id SERIAL PRIMARY KEY,
            cliente_id INT REFERENCES clienti(id),
            importo NUMERIC(10,2), data_ordine DATE
        );
    """)
    ids = []
    for _ in range(1000):
        cur.execute(
            "INSERT INTO clienti (nome, cognome, email, codice_fiscale, telefono, iban, data_nascita, citta) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
            (fake.first_name(), fake.last_name(), fake.email(), fake.ssn(),
             fake.phone_number(), fake.iban(), fake.date_of_birth(minimum_age=18, maximum_age=85), fake.city()),
        )
        ids.append(cur.fetchone()[0])
    cur.executemany(
        "INSERT INTO ordini (cliente_id, importo, data_ordine) VALUES (%s, %s, %s)",
        [(random.choice(ids), round(random.uniform(5, 500), 2), fake.date_between("-2y", "today"))
         for _ in range(5000)],
    )
print("Fatto: 1000 clienti e 5000 ordini")
