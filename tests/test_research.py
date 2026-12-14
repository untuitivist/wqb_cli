import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from wqb_cli.research.experiment import execute, inspect, load_plan
from wqb_cli.sdk import PluginContext
from wqb_cli.sqlitesimu.db import SqliteStore
from wqb_cli.tests.test_sqlitesimu import SETTINGS, SuccessfulGateway


class ResearchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.db = self.root / "experiments.db"
        self.context = PluginContext(None, None)

    def plan(self, steps, calls=0):
        path = self.root / "plan.json"
        path.write_text(json.dumps({"id": "trial", "steps": steps, "max_calls": calls}), encoding="utf-8")
        return load_plan(path)

    def test_resume_existing_batch_and_optimize_measured_results(self):
        candidates = [{"settings": SETTINGS, "regular": f"rank({field})"} for field in ("open", "close")]
        (self.root / "batch.json").write_text(json.dumps(candidates), encoding="utf-8")
        plan = self.plan(
            [
                {"id": "raw", "kind": "import", "file": "batch.json", "source": "test"},
                {"id": "queue", "kind": "enqueue", "input": "raw", "database": "batch.db"},
                {"id": "measure", "kind": "simulate", "input": "queue"},
                {"id": "tune", "kind": "optimize", "input": "measure", "decays": [5, 8, 8], "min_fitness": -5},
            ]
        )
        paused = execute(self.db, "trial", self.context, plan=plan, steps=2)
        self.assertEqual(paused["remaining"], 2)
        gateway = SuccessfulGateway()
        with patch("wqb_cli.research.experiment.WqbApiGateway", return_value=gateway):
            self.assertEqual(execute(self.db, "trial", self.context)["state"], "complete")
            execute(self.db, "trial", self.context)
        self.assertEqual(sum(call["method"] == "POST" for call in gateway.calls), 1)
        self.assertEqual(len(SqliteStore(self.root / "batch.db").list_runs(limit=2)), 1)
        output = inspect(self.db, "trial", "tune")["result"]["candidates"]
        self.assertEqual(len(output), 2)
        for item in output:
            self.assertEqual(item["payload"]["settings"]["decay"], 8)
            self.assertEqual(item["metadata"]["previous_decay"], 5)
            self.assertTrue(item["metadata"]["parent_experiment_id"])

    def test_ambiguous_external_call_is_not_replayed_on_resume(self):
        plan = self.plan(
            [
                {"kind": "wind", "id": "prices", "server_type": "data", "tool_name": "prices", "params": {}},
                {"kind": "model", "id": "review", "route": "analyst", "prompt": "Review", "inputs": ["prices"]},
            ],
            calls=2,
        )
        with (
            patch("wqb_cli.research.experiment.wind_status", return_value={"available": True}),
            patch("wqb_cli.research.experiment.call_wind", side_effect=TimeoutError) as call,
        ):
            with self.assertRaises(TimeoutError):
                execute(self.db, "trial", self.context, plan=plan)
            self.assertEqual(execute(self.db, "trial", self.context)["state"], "outcome_unknown")
            call.assert_called_once()
        receipt = self.root / "receipt.json"
        receipt.write_text('{"content":[{"text":"[10,20]"}]}', encoding="utf-8")
        config = {"models": {"analyst": {"model": "example", "url": "https://example.invalid/"}}}
        with (
            patch("wqb_cli.research.providers.load_config", return_value=config),
            patch("wqb_cli.research.providers.requests.post") as post,
        ):
            post.return_value.status_code = 200
            post.return_value.json.return_value = {"choices": [{"message": {"content": "reviewed"}}]}
            final = execute(self.db, "trial", self.context, resolution=receipt)
        self.assertEqual(final["state"], "complete")
        self.assertEqual(final["calls"], 2)
        body = post.call_args.kwargs["json"]
        self.assertEqual(body["model"], "example")
        self.assertEqual(json.loads(body["messages"][1]["content"])["prices"]["data"], [[10, 20]])

    def test_call_limit_checked_before_creating_experiment(self):
        plan = self.plan([{"kind": "model", "id": "m", "route": "review", "prompt": "Review"}])
        with self.assertRaisesRegex(ValueError, "max_calls"):
            execute(self.db, "trial", self.context, plan=plan)
        self.assertFalse(self.db.exists())
