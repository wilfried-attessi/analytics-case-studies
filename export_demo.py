"""Write only the aggregate metrics used by the public portfolio to stdout."""

import json

from azure_pipeline.sample import results as pipeline_results
from fraud_detection.review import results as fraud_results
from sql_analytics.report import results as sql_results


def snapshot():
    # Explicit field lists keep event-level fields out of the public dashboard.
    pipeline = {name: {k: audit[k] for k in ("received", "accepted", "excluded")}
                for name, audit in pipeline_results().items()}
    fraud = fraud_results()
    columns = ("category", "q", "profit", "sales", "margin_pct")
    business = [{k: row[k] for k in columns} for row in sql_results()]
    return {"pipeline": pipeline, "fraud": fraud, "business": business}


if __name__ == "__main__":
    print(json.dumps(snapshot(), indent=2, allow_nan=False))
