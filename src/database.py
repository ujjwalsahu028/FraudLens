import sqlite3
from contextlib import closing

import pandas as pd

from .config import DB, ROOT
from .data_validation import validate

queries = {
    p.stem: p.read_text()
    for p in sorted((ROOT / "sql").glob("*.sql"))
    if p.stem != "schema"
}


def build(d, path=DB):
    validate(d)
    path.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(path)) as con:
        con.executescript(
            "PRAGMA foreign_keys=ON; DROP TABLE IF EXISTS scores; DROP TABLE IF EXISTS events; DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS merchants;"
            + (ROOT / "sql/schema.sql").read_text()
        )
        d[["customer"]].drop_duplicates().to_sql(
            "customers", con, if_exists="append", index=False
        )
        merchants = d[["merchant"]].drop_duplicates()
        merchants.assign(
            segment=merchants.merchant.mod(4).map(
                dict(enumerate(["Retail", "Travel", "Food", "Services"]))
            )
        ).to_sql("merchants", con, index=False, if_exists="append")
        d.assign(ts=d.ts.astype(str)).to_sql(
            "events", con, index=False, if_exists="append"
        )
        if (
            con.execute("pragma foreign_key_check").fetchall()
            or con.execute("pragma integrity_check").fetchone()[0] != "ok"
        ):
            raise ValueError("Database integrity failure")


def query(name, limit=100, path=DB):
    with closing(sqlite3.connect(path)) as con:
        return pd.read_sql_query(queries[name], con, params={"n": limit})
