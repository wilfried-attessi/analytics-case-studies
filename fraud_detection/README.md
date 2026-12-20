# Fraud detection · Prioritizing payment reviews

[Change the review budget](https://wilfried-attessi.github.io/#fraud) · [Version française](https://wilfried-attessi.github.io/fr.html#fraud) · [Model and generator](review.py) · [Tests](test_review.py)

**Which payments would you review first?** With a budget of 50 checks, the contextual ranking finds **40 of 108** simulated anomalies. Sorting by the largest payments finds **19**. The contextual ranking still misses 68 cases.

## Reproduce the experiment

Run from the repository root using Python 3.12. No external packages or files are required.

```sh
python -m fraud_detection.review
python -m unittest fraud_detection.test_review -v
```

| Reviews | Detected | Amount-only detections | False alerts | Precision | Recall |
|---:|---:|---:|---:|---:|---:|
| 25 | 23 | 13 | 2 | 92% | 21.30% |
| 50 | 40 | 19 | 10 | 80% | 37.04% |
| 100 | 52 | 26 | 48 | 52% | 48.15% |
| 200 | 72 | 32 | 128 | 36% | 66.67% |

Going from 50 to 100 reviews adds **12 detections and 38 false alerts**. An operations team could use the marginal benefit of those 50 extra reviews when deciding how much analyst time to allocate.

## Method

- Generate 30,000 synthetic payments for 260 accounts over 90 days, with seed 1707. Keep the anomaly labels outside the payment features.
- Estimate the median log amount and median absolute deviation (MAD) on days 1–60 only, using 20,043 payments. Use a pooled profile for accounts with fewer than 15 observations.
- Compute a one-sided deviation with a scale of max(0.25, 1.4826 × MAD). Add 2 points for a new device and 1.5 for foreign activity. The weights are fixed heuristics. The score sets review priority and has no probability interpretation.
- Rank the same 9,957 later payments twice, once by score and once by amount. Compare equal-sized queues. Precision divides detections by reviews. Recall divides detections by the 108 simulated cases in the holdout.

**Limits.** The generator deliberately makes device changes, foreign activity and larger amounts more common among anomalies. The results describe that simulation only. They cannot establish real fraud rates or justify automated declines. The queue is ranked after the period closes. A live system would need real outcomes, time-based calibration and monitoring for drift and uneven false-alert rates.
