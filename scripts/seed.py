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
        DROP TABLE IF EXISTS orders, customers;
        CREATE TABLE customers (
            id SERIAL PRIMARY KEY,
            first_name TEXT, last_name TEXT, email TEXT,
            tax_code TEXT, phone TEXT, mobile TEXT, iban TEXT,
            birth_date DATE, city TEXT
        );
        CREATE TABLE orders (
            id SERIAL PRIMARY KEY,
            customer_id INT REFERENCES customers(id),
            amount NUMERIC(10,2), order_date DATE
        );
    """)
    ids = []
    for _ in range(1000):
        cur.execute(
            "INSERT INTO customers (first_name, last_name, email, tax_code, phone, iban, birth_date, city) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
            (fake.first_name(), fake.last_name(), fake.email(), fake.ssn(),
             fake.phone_number(), fake.iban(), fake.date_of_birth(minimum_age=18, maximum_age=85), fake.city()),
        )
        ids.append(cur.fetchone()[0])
    cur.executemany(
        "INSERT INTO orders (customer_id, amount, order_date) VALUES (%s, %s, %s)",
        [(random.choice(ids), round(random.uniform(5, 500), 2), fake.date_between("-2y", "today"))
         for _ in range(5000)],
    )
print("Done: 1000 customers and 5000 orders")
