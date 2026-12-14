from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from wqb_cli.cli import build_parser, handle_auth
from wqb_cli.commands.shortcut import handle_shortcut
from wqb_cli.core.registry import EndpointRegistry


class AuthOutputTests(unittest.TestCase):
    def test_auth_commands_save_native_response_in_requested_file(self) -> None:
        for command in ("status", "head", "login", "logout", "brainlabs", "persona", "support", "workday"):
            with self.subTest(command=command), tempfile.TemporaryDirectory() as temporary:
                target = Path(temporary) / "auth.json"
                args = build_parser(plugins=[]).parse_args(["auth", command, "--output", str(target)])
                reply = {"ok": True, "response": {"status_code": 200}}
                with patch("wqb_cli.cli.WqbClient") as client, patch("wqb_cli.cli.session_from_cookies"), \
                        patch("wqb_cli.cli.resolve_login_payload", return_value={}), patch("wqb_cli.cli.save_cookie_payload"):
                    client.return_value.call.return_value = reply
                    self.assertEqual(handle_auth(args), 0)
                self.assertEqual(json.loads(target.read_text(encoding="utf-8")), reply)


class AlphaReportTests(unittest.TestCase):
    def test_partial_report_fails_when_a_correlation_times_out(self) -> None:
        args = build_parser(plugins=[]).parse_args(["quick", "alpha-report", "abc"])

        def reply(request, **kwargs):
            timed_out = request.url.endswith("/correlations/prod")
            return {"ok": True, "response": {"status_code": 200, "wait_timed_out": timed_out, "body": {}}}

        with (
            patch("wqb_cli.commands.shortcut.session_from_cookies"),
            patch("wqb_cli.commands.shortcut.WqbClient.call", side_effect=reply),
            patch("wqb_cli.commands.shortcut.write_json") as write,
        ):
            self.assertEqual(handle_shortcut(args, EndpointRegistry.load()), 1)
        report = write.call_args.args[0]
        self.assertFalse(report["ok"])
        self.assertFalse(report["prod_correlation"]["ok"])
        self.assertTrue(report["yearly_stats"]["ok"])


if __name__ == "__main__":
    unittest.main()
