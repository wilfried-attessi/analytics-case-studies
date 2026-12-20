# Azure Functions · Order ingestion

[Try three batches](https://wilfried-attessi.github.io/#azure) · [Version française](https://wilfried-attessi.github.io/fr.html#azure) · [Function](function_app.py) · [Validation](pipeline.py)

**How much does a file retry inflate sales?** In this synthetic retail example the standard batch has 90 repeats. The retry has 1,450. Both yield **11,990 orders and CAD 2,478,490.81**. The SQL project consumes exactly those validated orders.

## Run locally

From the repository root with Python 3.12, the demo needs only the standard library.

```sh
python -m azure_pipeline.sample
python -m unittest azure_pipeline.test_pipeline -v
```

| Batch | Input lines | Valid orders | Repeats | Invalid schema | Malformed JSON | Conflicting lines |
|---|---:|---:|---:|---:|---:|---:|
| Standard | 12,140 | 11,990 | 90 | 32 | 8 | 20 |
| Retry | 13,500 | 11,990 | 1,450 | 32 | 8 | 20 |
| Schema incident | 13,159 | 11,935 | 90 | 940 | 64 | 130 |

## From a blob to an auditable batch

1. The Python v2 [entry point](function_app.py) listens on `incoming/{name}.jsonl`. Each UTF-8 line contains order_id, buyer_id, day (YYYY-MM-DD), category, sales and cost. Both amounts are integer CAD cents. Loss-making orders are valid.
2. [Validation](pipeline.py) rejects unknown fields, invalid dates and amounts, malformed JSON and duplicate JSON keys. Exact copies count once. If two valid records disagree on a single order ID, all copies of that ID are excluded. A conflict never resolves by arrival order.
3. The Azure output bindings write a sorted array to `curated/{name}.json` and counts plus accepted sales to `quality/{name}.json`. No payloads appear in the audit. A replay writes the same logical results to the same paths.
4. Feed the array to [the quarterly SQL report](../sql_analytics/). A retry with higher volume and stable sales calls for checking delivery logs. A schema incident calls for checking the source contract.

## Check the Azure adapter

Use a virtual environment and run these commands from the repository root.

```sh
python -m pip install -r azure_pipeline/requirements.txt
python azure_pipeline/check_bindings.py
```

The [SDK check](check_bindings.py) indexes the decorated function, verifies all three bindings and invokes the handler twice with mocked streams. This is a local test. It does not exercise the Functions host, permissions or Azure Storage. For a deployment, use this directory as the app root and configure AzureWebJobsStorage in the host environment. Keep all three containers private.

**Scope.** Each blob represents a bounded, complete batch processed in memory. Use an immutable name per batch. Separate source files can contain the same order ID, and the two outputs are written independently. A production process combining batches would also need a persistent order key and a completion check before downstream consumption.
