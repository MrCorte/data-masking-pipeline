import os

import psycopg
import yaml
from dotenv import load_dotenv
from psycopg import sql

from masking.techniques import apply

load_dotenv()

# parent tables first, then the tables that reference them
TABLE_ORDER = ["customers", "orders"]


def connect(prefix):
    return psycopg.connect(
        host="localhost",
        port=os.environ[f"{prefix}_PORT"],
        user=os.environ[f"{prefix}_USER"],
        password=os.environ[f"{prefix}_PASSWORD"],
        dbname=os.environ[f"{prefix}_DB"],
    )


def main():
    with open("config/classification.yaml") as f:
        config = yaml.safe_load(f)["tables"]

    with connect("SOURCE") as src, connect("TARGET") as dst:
        # empty the target: re-running always gives the same result
        dst.execute(
            sql.SQL("TRUNCATE {} CASCADE").format(
                sql.SQL(", ").join(sql.Identifier(t) for t in TABLE_ORDER)
            )
        )

        for table in TABLE_ORDER:
            rules = config[table]
            columns = list(rules)  # only classified columns (allowlist)
            column_list = sql.SQL(", ").join(sql.Identifier(c) for c in columns)

            select = sql.SQL("SELECT {} FROM {}").format(column_list, sql.Identifier(table))
            copy = sql.SQL("COPY {} ({}) FROM STDIN").format(sql.Identifier(table), column_list)

            count = 0
            with src.cursor(name=f"read_{table}") as reader, dst.cursor() as writer:
                reader.itersize = 1000  # read in blocks, not all in memory
                reader.execute(select)
                with writer.copy(copy) as cp:
                    for row in reader:
                        cp.write_row(
                            [apply(rules[c]["technique"], v, c) for c, v in zip(columns, row)]
                        )
                        count += 1
            print(f"{table}: {count} rows copied and masked")


if __name__ == "__main__":
    main()
