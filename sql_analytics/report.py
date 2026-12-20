"""Compute the quarterly report in memory, or read a local curated JSON array."""

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from azure_pipeline.pipeline import CATEGORIES, transform, valid
from azure_pipeline.sample import generate

QUERY = Path(__file__).with_name("performance.sql").read_text(encoding="utf-8")


def report(orders, year=2025):
    if not all(valid(r) for r in orders):
        raise ValueError("Expected validated orders")
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.execute("CREATE TABLE categories(category TEXT PRIMARY KEY)")
        db.executemany("INSERT INTO categories VALUES (?)", [(c,) for c in CATEGORIES])
        db.execute("""CREATE TABLE orders(
            order_id TEXT PRIMARY KEY, buyer_id TEXT NOT NULL, day TEXT NOT NULL,
            category TEXT NOT NULL, sales INTEGER NOT NULL, cost INTEGER NOT NULL)""")
        db.executemany("""INSERT INTO orders VALUES
            (:order_id, :buyer_id, :day, :category, :sales, :cost)""", orders)
        return [dict(row) for row in db.execute(QUERY, {"year": year})]


def results():
    orders, audit = transform(generate())
    rows = report(orders)
    if sum(r["sales"] for r in rows) != audit["sales"]:
        raise ValueError("Sales reconciliation failed")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--curated", type=Path, help="Local JSON array from the Azure function")
    parser.add_argument("--year", type=int, default=2025)
    args = parser.parse_args()
    data = (json.loads(args.curated.read_text(encoding="utf-8")) if args.curated
            else transform(generate())[0])
    print(json.dumps(report(data, args.year), indent=2))
