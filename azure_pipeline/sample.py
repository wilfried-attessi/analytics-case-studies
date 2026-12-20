"""Create a year's synthetic orders plus repeatable quality incidents, in memory."""

import json
from datetime import date, timedelta
from random import Random

from .pipeline import CATEGORIES, transform


def generate(scenario="regular"):
    incidents = {"regular": (90, 32, 8, 10), "retry": (1450, 32, 8, 10),
                 "schema": (90, 940, 64, 65)}
    repeats, errors, malformed, collisions = incidents[scenario]
    rng = Random(506)
    rows = []
    for i in range(12_000):
        day = date(2025, 1, 1) + timedelta(days=rng.randrange(365))
        category = rng.choices(CATEGORIES, weights=[3, 4, 3])[0]
        base, margin = {"Tech": (24500, 14), "Home": (13500, 27),
                        "Office": (6800, 34)}[category]
        cost = rng.randint(base // 3, base * 2)
        sales = round(cost * (100 + margin + rng.randint(-30, 30)) / 100)
        if day.month >= 10 and category == "Tech":
            sales = round(sales * 0.90)
        rows.append(dict(order_id=f"O{i:05}", buyer_id=f"B{rng.randrange(4400):04}",
                         day=day.isoformat(), category=category, sales=sales, cost=cost))
    # Select disjoint ranges so the source of every excluded row can be reconciled.
    rows += rows[:repeats]
    rows += [dict(r, sales="unknown") for r in rows[2000:2000 + errors]]
    rows += [dict(r, cost=0) for r in rows[4000:4000 + collisions]]
    lines = [json.dumps(r).encode() for r in rows] + [b'{"order_id":'] * malformed
    rng.shuffle(lines)
    return b"\n".join(lines)


def results():
    return {key: transform(generate(key))[1] for key in ("regular", "retry", "schema")}


if __name__ == "__main__":
    print(json.dumps(results(), indent=2))
