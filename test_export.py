import unittest

from export_demo import snapshot


class DemoTests(unittest.TestCase):
    def test_aggregate_contract(self):
        data = snapshot()
        self.assertEqual(set(data), {"pipeline", "fraud", "business"})
        for run in data["pipeline"].values():
            self.assertEqual(set(run), {"received", "accepted", "excluded"})
            self.assertEqual(set(run["excluded"]), {"invalid", "malformed", "duplicate", "conflict"})
            self.assertEqual(run["received"], run["accepted"] + sum(run["excluded"].values()))
        self.assertEqual(len(data["business"]), 12)
        for row in data["business"]:
            self.assertEqual(set(row), {"q", "category", "profit", "sales", "margin_pct"})
        fraud = data["fraud"]
        self.assertEqual(set(fraud), {"history", "holdout", "positives", "queues"})
        for queue in fraud["queues"]:
            self.assertEqual(set(queue), {"budget", "model", "amount"})
            for key in ("model", "amount"):
                self.assertEqual(set(queue[key]), {"found", "missed", "false_alerts", "precision", "recall"})
