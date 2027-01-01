import json
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from wqb_cli.cli import build_parser, handle_api
from wqb_cli.commands.discovery import MESSAGE_FEEDS, commands, route_matches
from wqb_cli.commands.user import handle_user
from wqb_cli.core.community_client import load_community_registry
from wqb_cli.core.help_center import load_help_center_registry
from wqb_cli.core.registry import EndpointRegistry


class ApiRefreshTests(unittest.TestCase):
    def test_raw_mutating_preview_never_sends_http(self):
        arguments = build_parser().parse_args([
            "api", "call", "POST", "/users/{user_id}/osmosis/scale-points", "--var", "user_id=self", "--dry-run",
        ])
        with patch("wqb_cli.cli.session_from_cookies"), \
             patch("wqb_cli.cli.WqbClient.call") as send, \
             patch("wqb_cli.cli.write_json") as output:
            self.assertEqual(handle_api(arguments), 0)
        send.assert_not_called()
        preview = output.call_args.args[0]
        self.assertTrue(preview["dry_run"])
        self.assertTrue(preview["request"]["mutating"])
        self.assertTrue(preview["request"]["url"].endswith("/users/self/osmosis/scale-points"))

    def test_registry_copies_and_new_contracts_agree(self):
        directory = Path(__file__).resolve().parents[1] / "resources/api_inventory"
        base = json.loads((directory / "api_inventory.json").read_text(encoding="utf-8"))
        complete = json.loads((directory / "api_inventory_complete.json").read_text(encoding="utf-8"))
        self.assertEqual(base["endpoints"], complete["endpoints"])
        self.assertEqual(len(complete["endpoints"]), 151)
        self.assertEqual(complete["method_case_count"], sum(len(e["methods"]) for e in complete["endpoints"]))
        registry = EndpointRegistry(complete)
        spc = registry.get("/competitions/spc/submissions").raw
        self.assertIn("modelFamily", spc["request_body"]["POST"]["required"])
        self.assertEqual(spc["options_schema"]["POST"]["sampleOutput"]["maxLength"], 100000)
        self.assertIn("POST", registry.get("/data-fields/{field_id}/visualize").methods)
        self.assertEqual(registry.get("/users/{user_id}/osmosis/scale-points/ALL").raw["success_statuses_by_method"], {"GET": [200, 204]})
        self.assertFalse(registry.get("/simulations").raw["region_agnostic"]["batch_supported"])
        for endpoint in registry.list():
            self.assertNotIn('"choices"', json.dumps(endpoint.raw.get("options_schema", {})))

    def test_native_mapping_covers_declared_paths_and_new_methods(self):
        parser = build_parser()
        routes = {route for command in commands(parser) for route in command.routes()}
        platform = EndpointRegistry.load()
        for registry in (platform, load_community_registry(), load_help_center_registry()):
            for endpoint in registry.list():
                if endpoint.path in MESSAGE_FEEDS:
                    self.assertEqual(route_matches(parser, endpoint.path, "GET")[0].name, "user messages")
                    continue
                mapped = {method for method, path in routes if path == endpoint.path}
                self.assertTrue(mapped.intersection(endpoint.methods), endpoint.path)
                if "GET" in endpoint.methods:
                    self.assertIn("GET", mapped, endpoint.path)
                if registry != platform or endpoint.path in platform.payload["latest_refresh"]["added_paths"]:
                    self.assertFalse(set(endpoint.methods) - {"HEAD", "OPTIONS"} - mapped, endpoint.path)

    def test_repository_snapshots_and_coverage_match_the_cli(self):
        root = Path(__file__).resolve().parents[1]
        if (root / "PKG-INFO").is_file():
            self.skipTest("The source distribution excludes per-endpoint snapshots and reports")
        directory = root / "resources/api_inventory"
        platform = EndpointRegistry.load()
        copies = [json.loads(f.read_text(encoding="utf-8")) for f in directory.glob("endpoints/**/endpoint.json")]
        self.assertEqual(sorted(copies, key=lambda item: item["path"]), [e.raw for e in platform.list()])
        parser = build_parser()
        routes = {route for command in commands(parser) for route in command.routes()}
        report = directory / "reports/business_cli_coverage.json"
        rows = json.loads(report.read_text(encoding="utf-8"))["rows"]
        expected = {(m, e.path) for e in platform.list() for m in e.methods if (m, e.path) in routes}
        expected.update(("GET", path) for path in MESSAGE_FEEDS)
        self.assertEqual(expected, {(row["method"], row["path"]) for row in rows})
        for row in rows:
            mapped = route_matches(parser, row["path"], row["method"])
            self.assertTrue(any(row["command"].startswith("wqb " + c.name) for c in mapped), row)

    def test_named_activity_preserves_path_query_and_failure_exit(self):
        registry = EndpointRegistry.load()
        arguments = build_parser().parse_args([
            "user", "activity", "base-payment", "--user-id", "self", "--param", "date>=2026-09-01",
        ])
        client = Mock()
        client.call.return_value = {"ok": False, "response": {"status_code": 403}}
        with patch("wqb_cli.commands.user.WqbClient", return_value=client), \
             patch("wqb_cli.commands.user.session_from_cookies"), \
             patch("wqb_cli.commands.user.write_json"):
            self.assertEqual(handle_user(arguments, registry), 1)
        positional, keyword = client.prepare.call_args
        self.assertEqual(positional[0].path, "/users/{user_id}/activities/{activity_name}")
        self.assertEqual(positional[1], "GET")
        self.assertEqual(keyword["path_vars"], {"user_id": "self", "activity_name": "base-payment"})
        self.assertEqual(keyword["params"], {"date>": "2026-09-01"})
        self.assertEqual(keyword["headers"], {"Accept": "application/json;version=3.0"})


if __name__ == "__main__":
    unittest.main()
