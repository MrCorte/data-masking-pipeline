import os

import psycopg
import pytest
from dotenv import load_dotenv
from psycopg import sql

load_dotenv()


def connect(prefix):
    return psycopg.connect(
        host="localhost",
        port=os.environ[f"{prefix}_PORT"],
        user=os.environ[f"{prefix}_USER"],
        password=os.environ[f"{prefix}_PASSWORD"],
        dbname=os.environ[f"{prefix}_DB"],
    )


@pytest.fixture(scope="module")
def src():
    with connect("SOURCE") as conn:
        yield conn


@pytest.fixture(scope="module")
def dst():
    with connect("TARGET") as conn:
        yield conn


def rows(conn, query):
    return conn.execute(query).fetchall()


def test_same_row_counts(src, dst):
    for query in ("SELECT count(*) FROM customers", "SELECT count(*) FROM orders"):
        assert rows(src, query) == rows(dst, query)


@pytest.mark.parametrize("column", ["email", "tax_code", "phone", "iban"])
def test_no_original_value_leaked(src, dst, column):
    query = sql.SQL("SELECT {c} FROM customers WHERE {c} IS NOT NULL").format(c=sql.Identifier(column))
    original = {r[0] for r in rows(src, query)}
    masked = {r[0] for r in rows(dst, query)}
    assert original.isdisjoint(masked)


def test_joins_preserved(src, dst):
    query = "SELECT customer_id, count(*) FROM orders GROUP BY 1 ORDER BY 1"
    assert rows(src, query) == rows(dst, query)
    joined = rows(dst, "SELECT count(*) FROM orders o JOIN customers c ON c.id = o.customer_id")
    assert joined[0][0] == rows(dst, "SELECT count(*) FROM orders")[0][0]


def test_birth_dates_generalized(dst):
    leftovers = rows(dst, """
        SELECT count(*) FROM customers
        WHERE birth_date IS NOT NULL
          AND (extract(month FROM birth_date) <> 1 OR extract(day FROM birth_date) <> 1)
    """)
    assert leftovers[0][0] == 0
