import json
import unittest

from .pipeline import transform
from .sample import generate


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(order_id="A", buyer_id="B", day="2024-02-29",
                        category="Home", sales=299, cost=350)

    def parse(self, *rows):
        return transform(b"\n".join(json.dumps(r).encode() for r in rows))

    def test_loss_is_a_valid_order(self):
        orders, audit = self.parse(self.row, self.row)
        self.assertEqual(orders, [self.row])
        self.assertEqual(audit["sales"], 299)
        self.assertEqual(audit["excluded"]["duplicate"], 1)

    def test_rejects_type_coercion_and_extra_fields(self):
        changes = [dict(day="2025-02-29"), dict(sales=True), dict(cost=1.5),
                   dict(sales=0), dict(cost=-1), dict(buyer_id=""), dict(extra=2)]
        orders, audit = self.parse(*(dict(self.row, **change) for change in changes), [])
        self.assertEqual(orders, [])
        self.assertEqual(audit["excluded"]["invalid"], len(changes) + 1)

    def test_malformed_lines_are_counted_without_payloads(self):
        _, audit = transform(b'\xff\nsecret\n{"x":1,"x":2}\n')
        self.assertEqual(audit["excluded"]["malformed"], 3)
        self.assertNotIn("secret", str(audit))

    def test_conflict_overrides_duplicates_in_any_order(self):
        other = dict(self.row, sales=300)
        for seq in ((self.row, self.row, other), (other, self.row, self.row)):
            orders, audit = self.parse(*seq)
            self.assertFalse(orders)
            self.assertEqual(audit["excluded"]["conflict"], 3)
            self.assertEqual(audit["excluded"]["duplicate"], 0)

    def test_batch_reconciliation_and_retry(self):
        orders, audit = transform(generate())
        self.assertEqual(orders, transform(generate("retry"))[0])
        self.assertEqual(audit["received"], audit["accepted"] + sum(audit["excluded"].values()))
        self.assertEqual(audit["accepted"], 11990)
        self.assertEqual(len({r["order_id"] for r in orders}), 11990)

    def test_empty_batch(self):
        self.assertEqual(transform(b"")[1]["received"], 0)
