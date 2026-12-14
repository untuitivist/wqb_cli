from __future__ import annotations

import unittest
from unittest.mock import Mock

from wqb_cli.commands.simu import (
    _child_simulation_ids,
    _classify_simulation_create,
    _classify_simulation_result,
    _create_and_wait_simulation,
)
from wqb_cli.core.client import WqbClient
from wqb_cli.core.registry import EndpointRegistry


class SimulationTests(unittest.TestCase):
    def test_poll_uses_only_the_id_from_the_location_path(self) -> None:
        registry = EndpointRegistry.load()
        client = WqbClient(registry, Mock())
        prepared = client.prepare(registry.get("/simulations"), "POST", json_body={})
        location = "/simulations/SIM123/?source=cli#progress"
        client.call = Mock(side_effect=[
            {"ok": True, "response": {"status_code": 201, "location": location}},
            {"ok": True, "response": {"body": {"status": "COMPLETE"}}},
        ])

        result = _create_and_wait_simulation(client, registry, prepared, 10)

        self.assertEqual(result["simulation_id"], "SIM123")
        self.assertEqual(client.call.call_args.args[0].url, registry.base_url + "/simulations/SIM123")

    def test_classify_create_as_waiting_for_results(self) -> None:
        result = {
            "ok": True,
            "response": {
                "status_code": 201,
                "location": "https://api.worldquantbrain.com/simulations/SIM123",
            },
        }

        classified = _classify_simulation_create(result, "SIM123")

        self.assertTrue(classified["ok"])
        self.assertEqual(classified["reason"], "simulation_created_waiting_for_results")
        self.assertEqual(classified["message"], "201 Created, waiting for results...")

    def test_classify_timeout_as_failure(self) -> None:
        result = {
            "ok": True,
            "response": {
                "wait_timed_out": True,
                "body": {"status": "PENDING"},
            },
        }

        classified = _classify_simulation_result(result)

        self.assertFalse(classified["ok"])
        self.assertEqual(classified["reason"], "simulation_wait_timed_out")

    def test_classify_warning_as_finished(self) -> None:
        result = {
            "ok": True,
            "response": {
                "wait_timed_out": False,
                "body": {"status": "WARNING", "alpha": "abc"},
            },
        }

        classified = _classify_simulation_result(result)

        self.assertTrue(classified["ok"])
        self.assertEqual(classified["reason"], "simulation_finished")

    def test_child_simulation_ids_accept_strings_and_objects(self) -> None:
        result = {
            "response": {
                "body": {
                    "children": [
                        "child-a",
                        {"id": "child-b"},
                        {"bad": "child-c"},
                    ]
                }
            }
        }

        self.assertEqual(_child_simulation_ids(result), ["child-a", "child-b"])


if __name__ == "__main__":
    unittest.main()
