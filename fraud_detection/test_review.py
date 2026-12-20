import unittest

from .review import CUTOFF, Payment, evaluate, fit, results, score, simulate


def payment(number, minute=1, account=0, cents=200):
    return Payment(number, minute, account, cents, False, False)


class ReviewTests(unittest.TestCase):
    def test_temporal_split_and_no_label_in_features(self):
        events, labels = simulate()
        self.assertTrue(labels)
        self.assertEqual(len({p.number for p in events}), 30_000)
        self.assertEqual(events, sorted(events, key=lambda p: (p.minute, p.number)))
        with self.assertRaises(ValueError):
            fit([payment(1), payment(2, CUTOFF)])
        self.assertEqual(set(vars(events[0])),
                         {"number", "minute", "account", "cents", "new_device", "abroad"})

    def test_cold_start_and_zero_mad(self):
        model = fit([payment(i) for i in range(20)] + [payment(21, account=1)])
        self.assertNotIn(1, model[0])
        self.assertEqual(score(payment(22, account=99), model), 0)
        self.assertGreater(score(payment(23, cents=900), model), 0)

    def test_personal_baseline(self):
        model = fit([payment(i, account=i % 2, cents=200 if i % 2 else 2000)
                     for i in range(50)])
        self.assertGreater(score(payment(51, account=1, cents=1900), model),
                           score(payment(52, account=0, cents=1900), model))

    def test_excludes_out_of_period_labels(self):
        queue = [payment(i) for i in range(5)]
        self.assertEqual(evaluate(queue, {1, 4, 99}, 3), dict(
            found=1, false_alerts=2, missed=1, precision=33.33, recall=50))
        self.assertIsNone(evaluate(queue, set(), 2)["recall"])
        with self.assertRaises(ValueError):
            evaluate(queue, set(), 6)

    def test_accounting_for_both_rankings(self):
        data = results()
        self.assertEqual(data["history"] + data["holdout"], 30_000)
        for method in ("model", "amount"):
            last = 0
            for queue in data["queues"]:
                row = queue[method]
                self.assertEqual(row["found"] + row["missed"], data["positives"])
                self.assertEqual(row["found"] + row["false_alerts"], queue["budget"])
                self.assertGreaterEqual(row["found"], last)
                last = row["found"]
