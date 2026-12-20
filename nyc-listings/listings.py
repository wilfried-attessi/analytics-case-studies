"""Summarize distinct listings without imputing missing prices as free nights."""
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import re
from statistics import mean, median
import sys


def price(value):
    text = str(value).strip()
    if not re.fullmatch(r"\$?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]{1,2})?", text):
        return None
    n = float(text.lstrip("$").replace(",", ""))
    return n if math.isfinite(n) and n > 0 else None


def describe(values):
    observed = [v for v in values if v is not None]
    return dict(listings=len(values), priced=len(observed),
                median=median(observed) if observed else None,
                mean=round(mean(observed), 2) if observed else None)


def summarize(rows):
    seen = {}
    rooms, by_borough = Counter(), defaultdict(list)
    duplicates = 0
    for row in rows:
        key = str(row["id"] or "").strip()
        if not key:
            raise ValueError("Listing ID is required")
        if key in seen:
            if row != seen[key]:
                raise ValueError("Conflicting rows for one listing ID")
            duplicates += 1
            continue
        seen[key] = dict(row)
        group = (row["neighbourhood_group"] or "").strip() or "Unknown"
        rooms[(row["room_type"] or "").strip() or "Unknown"] += 1
        by_borough[group].append(price(row["price"]))
    return {
        "duplicates_removed": duplicates,
        "overall": describe([v for group in by_borough.values() for v in group]),
        "boroughs": {k: describe(v) for k,v in sorted(by_borough.items())},
        "room_types": dict(rooms.most_common()),
    }


def example():
    fields = ("id","neighbourhood_group","room_type","price")
    rows = [(1,"Queens","Private room","$90"), (2,"Queens","Entire home","$180"),
            (2,"Queens","Entire home","$180"), (3,"Brooklyn","Private room",""),
            (4,"Brooklyn","Entire home","$210")]
    return [dict(zip(fields,row)) for row in rows]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with Path(sys.argv[1]).open(encoding="utf-8-sig",newline="") as source:
            result = summarize(csv.DictReader(source))
    else:
        result = summarize(example())
    print(json.dumps(result,indent=2))
