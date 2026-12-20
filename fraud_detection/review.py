"""Rank transactions for human review using past spending and payment context."""

from collections import defaultdict
from dataclasses import dataclass
import json
from math import log
from random import Random
from statistics import median

DAY = 24 * 60
CUTOFF = 60 * DAY


@dataclass(frozen=True)
class Payment:
    number: int
    minute: int
    account: int
    cents: int
    new_device: bool
    abroad: bool


def simulate(seed=1707):
    """Create 60 days of history and a 30-day holdout. Keep labels separate."""
    rng = Random(seed)
    profiles = [rng.uniform(900, 16000) for _ in range(260)]
    events, labels = [], set()
    for i in range(30_000):
        minute = rng.randrange(90 * DAY)
        account = rng.randrange(len(profiles))
        anomaly = rng.random() < 0.012
        if anomaly:
            labels.add(i)
        # Some anomalies resemble normal payments. Travelers can also trigger alerts.
        multiplier = rng.choice((1, 2, 4, 6, 8)) if anomaly else 1
        cents = round(profiles[account] * multiplier * rng.lognormvariate(0, 0.72))
        new_device = rng.random() < (0.68 if anomaly else 0.055)
        abroad = rng.random() < (0.46 if anomaly else 0.038)
        events.append(Payment(i, minute, account, cents, new_device, abroad))
    return sorted(events, key=lambda p: (p.minute, p.number)), labels


def fit(history):
    """Robust log-amount profile. Pool sparse accounts into the global baseline."""
    def profile(values):
        center = median(values)
        spread = median(abs(v - center) for v in values)
        return center, max(0.25, 1.4826 * spread)

    groups = defaultdict(list)
    for event in history:
        if event.minute >= CUTOFF:
            raise ValueError("Future payment in history")
        groups[event.account].append(log(event.cents))
    if not groups:
        raise ValueError("No history")
    fallback = profile([v for group in groups.values() for v in group])
    return {k: profile(v) for k, v in groups.items() if len(v) >= 15}, fallback


def score(payment, model):
    profiles, fallback = model
    center, scale = profiles.get(payment.account, fallback)
    deviation = max(0, (log(payment.cents) - center) / scale)
    # Fixed weights for the demonstration. This is a priority, not a probability.
    return deviation + 2 * payment.new_device + 1.5 * payment.abroad


def evaluate(ranking, labels, budget):
    if not 0 < budget <= len(ranking):
        raise ValueError("Review capacity outside holdout size")
    positives = sum(p.number in labels for p in ranking)
    found = sum(p.number in labels for p in ranking[:budget])
    return dict(found=found, false_alerts=budget - found, missed=positives - found,
                precision=round(100 * found / budget, 2),
                recall=round(100 * found / positives, 2) if positives else None)


def results(seed=1707):
    events, labels = simulate(seed)
    history = [p for p in events if p.minute < CUTOFF]
    holdout = [p for p in events if p.minute >= CUTOFF]
    model = fit(history)
    # Stable sort breaks ties in event order. Both queues share the same review budget.
    ranked = sorted(holdout, key=lambda p: -score(p, model))
    baseline = sorted(holdout, key=lambda p: -p.cents)
    return dict(history=len(history), holdout=len(holdout),
                positives=sum(p.number in labels for p in holdout),
                queues=[dict(budget=k, model=evaluate(ranked, labels, k),
                             amount=evaluate(baseline, labels, k)) for k in (25, 50, 100, 200)])


if __name__ == "__main__":
    print(json.dumps(results(), indent=2))
