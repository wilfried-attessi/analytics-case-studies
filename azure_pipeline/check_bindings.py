"""Run from this folder with the Azure Functions SDK installed."""

import json
import unittest
from unittest.mock import Mock

import azure.functions as func
from function_app import app


class BindingTest(unittest.TestCase):
    def test_indexing_and_replay(self):
        fn, = app.get_functions()
        metadata = json.loads(fn.get_function_json())["bindings"]
        self.assertEqual({b["name"]: (b["type"], b["path"]) for b in metadata}, {
            "source": ("blobTrigger", "incoming/{name}.jsonl"),
            "curated": ("blob", "curated/{name}.json"),
            "audit": ("blob", "quality/{name}.json"),
        })
        blob = Mock(spec=func.InputStream)
        order = dict(order_id="O1", buyer_id="B1", day="2025-01-01",
                     category="Home", sales=2200, cost=1200)
        blob.read.return_value = json.dumps(order).encode() + b"\ninvalid"
        curated, audit = Mock(spec=func.Out), Mock(spec=func.Out)
        for _ in range(2):
            fn.get_user_function()(blob, curated, audit)
            self.assertEqual(json.loads(curated.set.call_args.args[0]), [order])
            self.assertEqual(json.loads(audit.set.call_args.args[0])["accepted"], 1)
        for binding in (curated, audit):
            before, after = binding.set.call_args_list
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
