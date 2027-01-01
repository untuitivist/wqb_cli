import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import requests

from wqb_cli.cli import build_parser, main


class NativeResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = build_parser()

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.reply = requests.Response()
        self.reply.status_code = 200
        self.reply.headers["Content-Type"] = "application/json"
        self.reply._content = b'{"results":[]}'
        transport = patch("requests.Session.request", return_value=self.reply)
        self.send = transport.start()
        self.addCleanup(transport.stop)

    def call(self, *args, code=0):
        stdout = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        self.send.reset_mock()
        with redirect_stdout(stdout), patch("wqb_cli.cli.build_parser", return_value=self.parser), \
                self.assertRaises(SystemExit) as exit_info:
            main(["--cookies", str(self.root / "cookies.json"), *args])
        output = json.loads(stdout.buffer.getvalue())
        self.assertEqual(exit_info.exception.code, code, output)
        return output

    def test_native_reads_use_the_expected_request(self):
        for command, url in [
            ("user themes", "/users/self/themes"),
            ("alpha compare A", "/users/self/alphas/A/before-and-after-performance"),
            ("alpha team-compare T A", "/teams/T/alphas/A/before-and-after-performance"),
            ("alpha competition-compare C A", "/competitions/C/alphas/A/before-and-after-performance"),
            ("alpha turnover A", "/alphas/A/recordsets/turnover"),
            ("alpha submit-status A", "/alphas/A/submit"),
            ("user consultant-summary --user-id U", "/users/U/consultant/summary"),
            ("competition submissions C", "/competitions/C/submissions"),
            ("team get T", "/teams/T"),
            ("tag self T", "/tags/T/correlations/self"),
            ("platform message M", "/messages/M"),
        ]:
            with self.subTest(command=command):
                self.assertTrue(self.call(*command.split())["ok"])
                self.send.assert_called_once()
                self.assertEqual(self.send.call_args.args, ("GET", "https://api.worldquantbrain.com" + url))
        for command in [("user", "activity", "base-payment"), ("alpha", "tutorial", "A")]:
            result = self.call(*command)
            self.assertEqual(self.send.call_args.kwargs["headers"]["Accept"], "application/json;version=3.0")
            self.assertEqual(result["request"]["accept_sent"], "application/json;version=3.0")

    def test_search_filters_and_selection_request_file(self):
        result = self.call("search", "theme", "--type", "message", "--limit", "1")
        self.assertEqual(result["request"]["params"], {"query": "theme", "type": "message", "limit": "1"})
        result = self.call("consultant", "boards", "genius", "--date", "2026-10-01", "--aggregate", "user")
        self.assertTrue(result["request"]["url"].endswith("/consultant/boards/genius"))
        self.assertEqual(result["request"]["params"], {"date": "2026-10-01", "aggregate": "user"})
        result = self.call("competition", "spc", "submissions", "--model-family", "M", "--weight-min", "0")
        self.assertEqual(result["request"]["params"]["modelFamily"], "M")
        self.assertEqual(result["request"]["params"]["weight>"], "0")
        config = self.root / "request.json"
        config.write_text('{"params":{"selection":"own","settings.region":"EUR"}}', encoding="utf-8")
        self.call("simu", "super-selection", "--input", str(config), "--region", "USA", "--delay", "1",
                  "--universe", "TOP3000", "--selection-handling", "POSITIVE", "--selection-limit", "10")
        self.assertIsNone(self.send.call_args.kwargs["json"])
        self.assertEqual(self.send.call_args.kwargs["params"], {
            "selection": "own", "settings.region": "USA", "settings.delay": "1", "settings.universe": "TOP3000",
            "selectionHandling": "POSITIVE", "selectionLimit": "10",
        })

    def test_writes_preview_without_authentication_or_transport(self):
        for command, method in [
            ("platform agreement-accept ID", "POST"),
            ("platform mark-read ID", "PATCH"),
            ("user tutorial-start", "POST"),
            ("user simulation-settings-set --json {}", "POST"),
            ("competition accept ID", "POST"),
            ("team replace ID --json {}", "PUT"),
            ("team terminate ID", "POST"),
            ("tag delete ID", "DELETE"),
            ("tag update ID --json {}", "PATCH"),
            ("data visualize close", "POST"),
            ('competition spc create-submission --json {"modelFamily":"sample"}', "POST"),
        ]:
            with self.subTest(command=command), patch("wqb_cli.commands.resources.session_from_cookies") as auth:
                preview = self.call(*command.split(), "--dry-run")
                self.assertTrue(preview["dry_run"])
                self.assertTrue(preview["request"]["mutating"])
                self.assertEqual(preview["request"]["method"], method)
                auth.assert_not_called()
                self.send.assert_not_called()
        self.assertEqual(self.call("platform", "mark-read", "X", "--dry-run")["request"]["json_body"], {"read": True})
        self.assertEqual(self.call("data", "visualize", "X", "--dry-run")["request"]["params"]["instrumentType"], "EQUITY")

    def test_errors_are_not_success_and_do_not_replay_writes(self):
        self.reply.status_code = 500
        self.assertFalse(self.call("alpha", "list", code=1)["ok"])
        self.reply.status_code = 401
        self.assertFalse(self.call("team", "update", "T", "--json", "{}", code=1)["ok"])
        self.send.assert_called_once()
        for command in ("team get ../foo", "tag update ID --json []",
                        'competition spc create-submission --json {"modelVersion":"old"}'):
            self.assertFalse(self.call(*command.split(), code=1)["ok"])
            self.send.assert_not_called()

    def test_multipart_upload_and_preview(self):
        upload = self.root / "entry.csv"
        upload.write_bytes(b"a,b")
        args = ["competition", "upload", "C", "--description", "sample", "--file", str(upload)]
        preview = self.call(*args, "--dry-run")
        self.send.assert_not_called()
        self.assertEqual(preview["request"]["upload_file"], str(upload))
        self.call(*args)
        request = self.send.call_args
        self.assertEqual(request.args, ("POST", "https://api.worldquantbrain.com/competitions/C/submissions"))
        self.assertEqual(json.loads(request.kwargs["data"]["submission"]), {"description": "sample"})
        self.assertEqual(request.kwargs["files"]["file"].name, str(upload))
        self.assertTrue(request.kwargs["files"]["file"].closed)

    def test_binary_download_is_exclusive_and_rejects_error_pages(self):
        file = self.root / "icon.svg"
        args = ["competition", "icon", "C", "--save-as", str(file)]
        self.reply.headers["Content-Type"] = "text/html"
        self.reply._content = b"<html>login</html>"
        self.assertFalse(self.call(*args, code=1)["ok"])
        self.assertFalse(file.exists())
        self.reply.headers["Content-Type"] = "image/svg+xml"
        self.reply._content = b"<svg/>"
        self.assertTrue(self.call(*args)["ok"])
        self.reply._content = b"another image"
        self.assertFalse(self.call(*args, code=1)["ok"])
        self.assertFalse(self.call(*args, "--output", str(file), code=1)["ok"])
        self.send.assert_not_called()
        self.assertEqual(file.read_bytes(), b"<svg/>")

    def test_forum_comment_and_profile(self):
        for parts, path in [
            (["me"], "/users/me.json"),
            (["comment", "101", "202"], "/community/posts/101/comments/202.json"),
        ]:
            preview = self.call("community", *parts, "--dry-run")
            self.assertTrue(preview["request"]["url"].endswith(path))
            self.send.assert_not_called()
