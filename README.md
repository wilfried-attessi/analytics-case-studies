# Analytics Case Studies

## Three projects you can run

[Interactive demos](https://wilfried-attessi.github.io/#lab) · [Démos en français](https://wilfried-attessi.github.io/fr.html#lab)

| Project | Decision | Code |
|---|---|---|
| [Azure Functions pipeline](azure_pipeline/) | Can a batch retry inflate sales? Reconcile 13,500 lines to 11,990 orders. | [Blob bindings](azure_pipeline/function_app.py) · [Validation](azure_pipeline/pipeline.py) |
| [Fraud detection](fraud_detection/) | With 50 reviews, which ranking catches more simulated anomalies? | [Robust scoring](fraud_detection/review.py) · [Tests](fraud_detection/test_review.py) |
| [SQL business analytics](sql_analytics/) | Why does the Q4 sales leader finish last on gross profit? | [CTEs and window functions](sql_analytics/performance.sql) · [Tests](sql_analytics/test_report.py) |

The pipeline and SQL report share the same synthetic orders. The payment study generates a separate chronological sample. All three run locally on Python 3.12 using the standard library. Only the optional [Azure binding check](azure_pipeline/#check-the-azure-adapter) needs an SDK.

```sh
git clone https://github.com/wilfried-attessi/analytics-case-studies.git
cd analytics-case-studies
python -m unittest discover -v
python -m azure_pipeline.sample
python -m fraud_detection.review
python -m sql_analytics.report
```

[export_demo.py](export_demo.py) recomputes the aggregates behind the interactive demos. All sample records are generated in memory.

## Academic projects

### [NYC Airbnb · Run the pricing and room-type example](nyc-listings/)

A five-person sprint took 42,336 input rows down to 42,000 distinct listings. Only 41,990 had usable prices. I implemented price summaries by borough and the room-type distribution. The public [Python example](nyc-listings/listings.py) demonstrates the denominator checks on synthetic records and includes [tests](nyc-listings/test_listings.py).

## Additional studies

Four short team projects covering predictive, prescriptive and BI work. Each was done by a team of four; on each one I worked across framing the problem, building the analysis and interpreting the results into recommendations.

| Project | Question | Tools | Headline result |
|---|---|---|---|
| [Airline delay risk](#1-airline-delay-risk-tableau--python) | Which flights will be late, and what can operations do about it? | Tableau, TabPy, Python | Random Forest explains 63.5% of delay variation |
| [Retail BI with forecasting](#2-retail-bi-dashboard-with-forecasting-and-what-if-power-bi) | Where will profit go, and what if we change discounts? | Power BI, DAX | Forecast + customer clusters + what-if pricing in one page |
| [Prescriptive models](#3-prescriptive-models-optimisation-and-simulation) | Which units are efficient, how to invest $500K, how much stock to hold? | Linear programming, simulation | 12% return at 10.9% risk; platform NPV +$26K |
| [Toronto building permits](#4-toronto-building-permits-20002025-sql--statistics) | Does construction spending predict new housing? | SQL, regression | R² = 0.78 between yearly cost and dwelling units |

---

## 1. Airline delay risk (Tableau + Python)
Three-table airline dataset (flights, delay details, airports).

- **Situation:** average delay 60.7 min, 45% of flights with a high delay, 6.3% cancelled.
- **Drivers:** snow (93.9 min average delay) and fog (68.4) versus clear weather (29.3); high traffic adds the most delay (81.1 min).
- **Prediction:** Random Forest called from Tableau through TabPy, using weather, traffic, distance, departure hour, airport capacity and airport risk → **MAE 15.4 min, RMSE 20.4 min, R² 0.635**. A monthly forecast by airport risk level complements it.
- **Dashboards:** operational overview, predictive risk, prescriptive strategy.
- **Recommendations:** snow and fog response plans, schedule buffers in high-traffic periods, monitoring of high-risk routes and airports, early intervention using prediction scores.

## 2. Retail BI dashboard with forecasting and what-if (Power BI)
Star schema (Orders fact + Customer, Product, Date, Region dimensions), cleaned in Power Query.

- Added **external data**: daily USD/CAD exchange rates from the Bank of Canada, modelled as an outrigger table.
- **Forecasting:** Power BI time-series forecast of profit with a 95% confidence band.
- **Customer clustering:** high, medium and low-value segments from sales and profit.
- **Regression:** how sales and discount levels drive profit.
- **What-if parameters:** simulate the profit impact of different discount levels and exchange rates directly in the dashboard.

## 3. Prescriptive models (optimisation and simulation)
- **Data Envelopment Analysis:** input-oriented DEA (variable returns to scale) on five restaurants – three efficient, two close to the frontier with room to reduce inputs.
- **Portfolio optimisation:** minimum-variance allocation of $500,000 under constraints, reaching the required **12.00% expected return with 10.86% standard deviation**.
- **Investment decision:** the analytics platform used to run the model pays off – **NPV $26,150, IRR 31.5%, ROI 129%**.
- **Inventory simulation:** 20-cycle simulation of lead-time demand for AI accelerator chips – average 82 units, but the upper tail reaches 160, so the reorder point must sit well above the average to avoid stock-outs.

## 4. Toronto building permits (2000–2025, SQL + statistics)
City of Toronto building permit records, queried from a SQL database, exported to CSV for modelling.

- SQL: yearly permit volumes, construction cost per dwelling unit, permits by structure type (210 types).
- **Linear regression:** yearly estimated construction cost predicts the number of dwelling units created – **R² = 0.777**, p < 0.05.
- **Pearson correlation:** residential and commercial permit volumes move together – **r = 0.72**, statistically significant.
- Finding: commercial permits make up 56% of the volume; construction investment rises sharply in recent years, passing $2 billion.
