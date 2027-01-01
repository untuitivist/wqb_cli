import io
import json
import shlex
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from wqb_cli.cli import build_parser, main
from wqb_cli.commands.discovery import TOPICS, commands


class DiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = build_parser()

    def run_cli(self, *words, code=0):
        stdout = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", write_through=True)
        stderr = io.StringIO()
        with patch("wqb_cli.cli.build_parser", return_value=self.parser), \
                patch("requests.Session.request") as send, redirect_stdout(stdout), redirect_stderr(stderr), \
                self.assertRaises(SystemExit) as exit_info:
            main(list(words))
        send.assert_not_called()
        output = stdout.buffer.getvalue().decode()
        self.assertEqual(exit_info.exception.code, code, stderr.getvalue() or output)
        return output, stderr.getvalue()

    def find(self, *words):
        return json.loads(self.run_cli("find", *words)[0])

    def test_offline_tasks_options_and_aliases(self):
        cases = {
            "如何查看某个Alpha对组合的影响": "alpha compare",
            "组合收益": "alpha compare",
            "当期主题": "user themes",
            "主题公告": "search",
            "theme announcements": "search",
            "季度金字塔": "user pyramid-alphas",
            "Genius排名": "consultant boards genius",
            "基础付款": "user activity",
            "查询我的Base Payment": "user activity",
            "查回测历史": "user simulation-activity",
            "查我的比赛提交": "competition submissions",
            "查Genius季度榜单": "consultant boards genius",
            "获取Alpha详情": "alpha get",
            "查看某个字段的使用次数": "alpha field-usage",
            "find data fields": "data fields",
            "query simulation results": "simu get",
            "团队协议": "team agreement",
            "下载竞赛图标": "competition icon",
            "production correlation": "alpha correlation prod",
            "how to check production correlation": "alpha correlation prod",
            "portfolio impact": "alpha compare",
            "SC": "alpha correlation self",
            "Super Alpha selection": "simu super-selection",
            "字段使用次数": "alpha field-usage",
            "回测断点续跑": "sqlitesimu resume",
            "本地论坛": "sqlitecom search",
            "论坛定时同步": "community auto-sync enable",
            "定时更新帖子数据库": "community auto-sync enable",
            "get current themes": "user themes",
            "我想查我的Alpha": "alpha list",
            "查用户的帖子": "community user-posts",
            "community auto-sync on": "community auto-sync enable",
            "quick whoami": "shortcut whoami",
            "--model-family": "competition spc submissions",
        }
        with patch("wqb_cli.cli.session_from_cookies") as session, patch("wqb_cli.cli.load_registry") as registry:
            for query, expected in cases.items():
                with self.subTest(query=query):
                    top = self.find(query, "--limit", "1")["results"]
                    self.assertEqual([row["command"] for row in top], ["wqb " + expected])
                    self.assertEqual(top[0]["help"], "wqb " + expected + " --help")
            session.assert_not_called()
            registry.assert_not_called()
        self.assertEqual(self.find("PC")["count"], 1)
        self.assertIn("--settings-region", self.find("--limit", "1", "--settings-region")["results"][0]["options"])
        for terms in (["alpha", "--settings-region"], ["--settings-region", "alpha"]):
            match = self.find(*terms, "--limit", "1")["results"][0]
            self.assertIn("--settings-region", match["options"])
        self.assertFalse(self.find("--not-a-wqb-option")["results"])
        self.assertIn("--status ACTIVE", self.find("已提交")["results"][0]["example"])
        self.assertIn("--status UNSUBMITTED", self.find("未提交")["results"][0]["example"])
        self.assertNotIn("--status", self.find("/users/self/alphas")["results"][0]["example"])

    def test_search_entry_points_and_file(self):
        self.assertIn("wqb find", self.run_cli("--help")[0])
        expected = self.find("选池")
        for command in (["--help", "选池"], ["docs", "search", "选池"], ["-h", "选池"]):
            self.assertEqual(json.loads(self.run_cli(*command)[0]), expected)
        self.assertEqual(self.find("zzzz-nonsensical")["results"], [])
        self.run_cli("find", "topic", "--limit", "0", code=1)
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "results.json"
            self.run_cli("find", "选池", "--output", str(target))
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), expected)

    def test_route_specificity_and_credentials(self):
        for path, command in [
            ("GET /users/self/themes", "user themes"),
            ("/users/self/alphas/X/before-and-after-performance", "alpha compare"),
            ("GET /consultant/boards/genius", "consultant boards genius"),
            ("GET /api/v2/community/posts/123.json", "community get"),
            ("/api/v2/help_center/en-us/articles/123.json", "help-center get"),
            ("GET /alphas/ABC/submit", "alpha submit-status"),
            ("POST /alphas/ABC/submit", "alpha submit"),
            ("POST /competitions/spc/submissions", "competition spc create-submission"),
            ("POST /competitions/CUP/submissions", "competition upload"),
            ("OPTIONS /simulations", "simu options"),
        ]:
            with self.subTest(path=path):
                self.assertEqual(self.find(path)["results"][0]["command"], "wqb " + command)
        for path in ("DELETE /users/self/themes", "PATCH /messages/notifications", "https://example.org/users/self/themes"):
            self.assertFalse(self.find(path)["results"])
        url = "https://name:private@api.worldquantbrain.com/users/self/themes?token=private"
        result = self.find(url)
        self.assertEqual(result["query"], "/users/self/themes")
        self.assertNotIn("private", str(result))
        self.assertIn("--type NOTIFICATION", self.find("/messages/notifications")["results"][0]["example"])
        self.assertIn("base-payment", self.find("/users/self/activities/base-payment")["results"][0]["example"])

    def test_examples_parse_and_topics_point_to_real_commands(self):
        known = {c.name: c for c in commands(self.parser)}
        self.assertFalse(set(TOPICS) - known.keys())
        for name, command in known.items():
            example = command.result(name).get("example")
            if example:
                with self.subTest(name=name):
                    self.parser.parse_args(shlex.split(example)[1:])

    def test_external_plugin_is_discoverable_without_running_it(self):
        class ExamplePlugin:
            name = "lab"

            def register(self, subparsers):
                root = subparsers.add_parser("lab")
                root.add_argument("--experiment-id")
                return root

            def handle(self, args, context):
                raise AssertionError("Search ran a plugin action")

        with patch.object(self, "parser", build_parser([ExamplePlugin()])):
            self.assertEqual(self.find("--experiment-id")["results"][0]["command"], "wqb lab")

    def test_generic_calls_hint_on_stderr_only(self):
        for prefix, path, name in [
            ([], "/users/self/themes", "user themes"),
            (["community"], "/api/v2/community/posts.json", "community list"),
            (["help-center"], "/api/v2/help_center/articles/search.json", "help-center search"),
        ]:
            with self.subTest(path=path):
                stdout, stderr = self.run_cli(*prefix, "api", "call", "GET", path, "--dry-run")
                self.assertTrue(json.loads(stdout)["dry_run"])
                self.assertIn("wqb " + name, stderr)
