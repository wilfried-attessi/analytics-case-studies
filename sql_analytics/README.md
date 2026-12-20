# SQL business analytics · Growth versus gross profit

[Explore the four quarters](https://wilfried-attessi.github.io/#business) · [Version française](https://wilfried-attessi.github.io/fr.html#business) · [SQL](performance.sql) · [Tests](test_report.py)

**Which category earns the most despite selling less?** In the fourth quarter, Tech leads sales, but ranks last by gross profit. Home brings in **CAD 52,404.78** of gross profit on lower revenue. The synthetic generator applies a 10% reduction to Tech prices in Q4. This is a controlled pricing scenario.

| Q4 2025 | Sales (CAD) | Gross profit (CAD) | Gross margin | Profit rank |
|---|---:|---:|---:|---:|
| Home | 247,815.02 | 52,404.78 | 21.15% | 1 |
| Office | 98,605.82 | 25,020.17 | 25.37% | 2 |
| Tech | 267,480.29 | 5,692.95 | 2.13% | 3 |

## Run from the repository root

Python 3.12 includes the SQLite engine used here. The default run builds the [Azure pipeline sample](../azure_pipeline/) in memory and prints 12 aggregate rows.

```sh
python -m sql_analytics.report
python -m unittest sql_analytics.test_report -v
```

To read a local JSON array produced by the Azure adapter, run `python -m sql_analytics.report --curated path/to/batch.json --year 2025`. Keep that file outside the repository.

## What to inspect

- **Grain.** One validated order per primary key. The [loader](report.py) rejects duplicate IDs. The default example has 11,990 orders. Annual sales reconcile to 247,849,081 cents.
- **Missing quarters.** A recursive CTE crosses the four quarters with every category before joining orders. LAG therefore compares adjacent calendar quarters. Growth is null for Q1 and for a zero prior denominator.
- **Customer history.** MIN over each buyer runs before the year filter. A returning buyer had a purchase in any category before the quarter began. Each buyer counts once per category and quarter. History is limited to the loaded batch.
- **Margin.** Divide total sales less cost by total sales, in integer cents before division. A category with no sales has a null margin. Gross profit excludes overhead.
- **Competition.** DENSE_RANK preserves ties within each quarter. SUM over an explicit row frame accumulates year-to-date gross profit within category.

The tests also compare every SQL group to an independent Python calculation, including negative profits, gaps and ties.
