"""Validate one bounded JSON Lines batch, with all money in CAD cents."""

import json
import re
from collections import Counter
from datetime import date

CATEGORIES = ("Tech", "Home", "Office")
FIELDS = {"order_id", "buyer_id", "day", "category", "sales", "cost"}


def valid(row):
    if not isinstance(row, dict) or row.keys() != FIELDS:
        return False
    for key in ("order_id", "buyer_id"):
        if not isinstance(row[key], str) or not re.fullmatch(r"[A-Z0-9-]{1,32}", row[key]):
            return False
    try:
        if date.fromisoformat(row["day"]).isoformat() != row["day"]:
            return False
    except (TypeError, ValueError):
        return False
    return (row["category"] in CATEGORIES
            and all(type(row[k]) is int and 0 <= row[k] <= 100_000_000
                    for k in ("sales", "cost"))
            and row["sales"] > 0)


def unique_keys(pairs):
    row = dict(pairs)
    if len(row) != len(pairs):
        raise ValueError("ambiguous JSON")
    return row


def transform(batch: bytes):
    """Count each physical line once. Quarantine every variant of a conflicting ID."""
    counts = Counter(malformed=0, invalid=0, duplicate=0, conflict=0)
    first, copies, conflicts = {}, Counter(), set()
    lines = batch.splitlines()
    for line in lines:
        try:
            row = json.loads(line.decode("utf-8"), object_pairs_hook=unique_keys)
        except (ValueError, RecursionError):
            counts["malformed"] += 1
            continue
        if not valid(row):
            counts["invalid"] += 1
            continue
        key = row["order_id"]
        copies[key] += 1
        if row != first.setdefault(key, row):
            conflicts.add(key)

    orders = []
    for key, row in sorted(first.items()):
        if key in conflicts:
            counts["conflict"] += copies[key]
        else:
            counts["duplicate"] += copies[key] - 1
            orders.append(row)
    audit = {"received": len(lines), "accepted": len(orders),
             "excluded": dict(counts), "sales": sum(o["sales"] for o in orders)}
    return orders, audit
