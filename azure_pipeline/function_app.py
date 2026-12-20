"""Azure Functions Python v2 entry point. Run the Functions host from this folder."""

import json

import azure.functions as func

from pipeline import transform

app = func.FunctionApp()


@app.blob_trigger(arg_name="source", path="incoming/{name}.jsonl",
                  connection="AzureWebJobsStorage")
@app.blob_output(arg_name="curated", path="curated/{name}.json",
                 connection="AzureWebJobsStorage")
@app.blob_output(arg_name="audit", path="quality/{name}.json",
                 connection="AzureWebJobsStorage")
def ingest(source: func.InputStream, curated: func.Out[str], audit: func.Out[str]):
    orders, summary = transform(source.read())
    curated.set(json.dumps(orders, sort_keys=True))
    audit.set(json.dumps(summary, sort_keys=True))
