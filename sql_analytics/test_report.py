import sqlite3
import unittest

from azure_pipeline.pipeline import transform
from azure_pipeline.sample import generate
from .report import report


def order(order_id, day, sales=100, cost=70, category="Home", buyer="B"):
    return dict(order_id=order_id, day=day, sales=sales, cost=cost,
                category=category, buyer_id=buyer)


class ReportTests(unittest.TestCase):
    def test_no_sales_returns_full_grid_and_null_rates(self):
        rows = report([])
        self.assertEqual(len(rows), 12)
        for row in rows:
            self.assertEqual(row["profit_rank"], 1)
            self.assertIsNone(row["margin_pct"])
            self.assertIsNone(row["growth_pct"])
            self.assertIsNone(row["returning_pct"])

    def test_missing_quarter_and_weighted_margin(self):
        rows = report([order("A", "2025-03-31", 900, 600),
                       order("B", "2025-03-31", 100, 200),
                       order("C", "2025-07-01")])
        q1, q2, q3, q4 = [r for r in rows if r["category"] == "Home"]
        self.assertEqual(q1["margin_pct"], 20)
        self.assertEqual(q2["growth_pct"], -100)
        self.assertEqual(q3["prior_sales"], 0)
        self.assertIsNone(q3["growth_pct"])
        self.assertEqual(q4["ytd_profit"], 230)

    def test_returning_customers_across_years_and_categories(self):
        rows = report([order("A", "2024-12-31", category="Tech"),
                       order("B", "2025-01-01"), order("C", "2025-03-15"),
                       order("D", "2025-02-12", buyer="C")])
        row = rows[0]
        self.assertEqual((row["buyers"], row["returning_buyers"]), (2, 1))
        self.assertEqual(row["returning_pct"], 50)
        self.assertEqual(row["orders"], 3)

    def test_ties_and_negative_profit(self):
        rows = report([order("A", "2025-01-10"), order("B", "2025-01-12", category="Tech"),
                       order("C", "2025-01-20", cost=130, category="Office")])
        self.assertEqual([r["profit_rank"] for r in rows[:3]], [1, 1, 2])
        self.assertEqual(rows[2]["margin_pct"], -30)

    def test_unique_order_id(self):
        with self.assertRaises(sqlite3.IntegrityError):
            report([order("A", "2025-01-01")] * 2)

    def test_every_quarter_reconciles_with_source(self):
        orders, audit = transform(generate())
        rows = report(orders)
        self.assertEqual(sum(r["sales"] for r in rows), audit["sales"])
        self.assertEqual(sum(r["orders"] for r in rows), audit["accepted"])
        for row in rows:
            selected = [o for o in orders if o["category"] == row["category"]
                        and (int(o["day"][5:7]) - 1) // 3 + 1 == row["q"]]
            self.assertEqual(row["sales"], sum(o["sales"] for o in selected))
            self.assertEqual(row["profit"], sum(o["sales"] - o["cost"] for o in selected))
