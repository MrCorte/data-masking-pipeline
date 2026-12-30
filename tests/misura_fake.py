"""Seconds spent masking the names of 20,000 customers with `fake` (lower is better).

Run with: PYTHONPATH=. .venv/bin/python tests/misura_fake.py
"""
import os
import time

from faker import Faker

from masking.techniques import apply

CUSTOMERS = 20_000

os.environ["MASKING_KEY"] = "aa" * 32

# same generator as scripts/seed.py, so names repeat as often as in the test data
source = Faker("it_IT")
source.seed_instance(42)
customers = [(source.first_name(), source.last_name()) for _ in range(CUSTOMERS)]
print(f"{len({f for f, _ in customers})} distinct first names, {len({l for _, l in customers})} distinct last names")

start = time.perf_counter()
for first_name, last_name in customers:
    apply("fake", first_name, "first_name")
    apply("fake", last_name, "last_name")
print(f"{time.perf_counter() - start:.4f}")
