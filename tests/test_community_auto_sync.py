from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from wqb_cli.cli import build_parser
from wqb_cli.commands.community import handle_community
from wqb_cli.core import community_auto_sync as auto
from wqb_cli.core import community_scheduler as scheduler
from wqb_cli.core.community_sqlite import query_storage


class AutoSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = build_parser(plugins=[])

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="forum sync ")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.db = self.root / "forum.sqlite3"
        state = patch.object(auto, "STATE", self.root / "schedule.json")
        state.start()
        self.addCleanup(state.stop)
        backend = patch.object(auto, "scheduler", return_value=True)
        self.scheduler = backend.start()
        self.addCleanup(backend.stop)
        env = patch.dict(os.environ, WQB_COMMUNITY_SQLITE=str(self.db))
        env.start()
        self.addCleanup(env.stop)

    def command(self, *args):
        output = self.root / "result.json"
        parsed = self.parser.parse_args(["community", "auto-sync", *args, "--output", str(output)])
        self.assertEqual(handle_community(parsed), 0)
        return json.loads(output.read_text(encoding="utf-8"))

    def test_default_replace_status_and_disable_keep_database(self):
        self.assertFalse(self.command("status")["enabled"])
        self.scheduler.assert_not_called()
        self.db.write_bytes(b"existing database")
        with patch.object(auto.time, "time", return_value=1_800_000_017):
            first = self.command("enable")
        self.assertEqual(first["interval"], "24h")
        self.assertEqual(first["sqlite"], str(self.db.resolve()))
        self.assertEqual(auto._read()["due"], 1_800_000_017 + 86400)
        daily = self.command("on", "--at", "08:30", "--topic", "23", "--sqlite", "another db.sqlite3")
        self.assertEqual(daily, self.command("status"))
        self.assertEqual(daily["topic"], "23")
        self.assertEqual(daily["sqlite"], str(Path("another db.sqlite3").resolve()))
        self.assertNotIn("interval", daily)
        self.scheduler.return_value = False
        self.assertFalse(self.command("status")["enabled"])
        self.assertFalse(self.command("off")["enabled"])
        self.assertFalse(self.command("disable")["enabled"])
        self.assertFalse(auto.STATE.exists())
        self.assertEqual(self.db.read_bytes(), b"existing database")

    def test_invalid_schedules_do_not_register(self):
        for option in (("--at", "24:00"), ("--at", "03:60"), ("--interval", "0h"),
                       ("--interval", "32d"), ("--interval", "5s"), ("--topic", "abc")):
            with self.subTest(option=option), self.assertRaises(ValueError):
                self.command("enable", *option)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.command("enable", "--at", "08:30", "--interval", "6h")
        self.scheduler.assert_not_called()

    def test_failed_replacement_preserves_previous_schedule(self):
        self.command("enable", "--at", "00:00")
        previous = auto._read()
        self.scheduler.side_effect = RuntimeError("access denied")
        with self.assertRaisesRegex(RuntimeError, "access denied"):
            self.command("enable", "--interval", "2d", "--unattended")
        self.assertEqual(auto._read(), previous)

    def test_catch_up_once_and_resume_on_original_interval(self):
        with patch.object(auto.time, "time", return_value=1_800_000_017):
            self.command("enable", "--interval", "6h", "--topic", "123")
            self.assertEqual(auto.run_due(), 0)
        self.assertFalse(self.db.exists())
        due = auto._read()["due"]
        with patch.object(auto.time, "time", return_value=due + 13 * 3600), \
                patch("wqb_cli.core.community_client.CommunityClient") as client:
            client.return_value.get_json.return_value = {"posts": [], "next_page": None}
            self.assertEqual(auto.run_due(), 0)
            self.assertEqual(auto.run_due(), 0)
        client.return_value.get_json.assert_called_once()
        self.assertEqual(auto._read()["due"], due + 18 * 3600)
        self.assertEqual(self.command("status")["last_run"]["status"], "COMPLETE")
        rows = query_storage(self.db, "SELECT scope FROM community_sync_state")["rows"]
        self.assertEqual(rows, [["topic:123"]])

    def test_daily_run_and_failed_sync_report(self):
        now = datetime(2026, 12, 15, 8, 29).timestamp()
        with patch.object(auto.time, "time", return_value=now):
            self.command("on", "--at", "08:30")
        self.assertEqual(auto._read()["due"], now + 60)
        with patch.object(auto.time, "time", return_value=now + 60), \
                patch.object(auto, "_sync", side_effect=RuntimeError("offline")):
            self.assertEqual(auto.run_due(), 1)
        status = self.command("status")
        self.assertEqual(status["last_run"]["detail"], "offline")
        self.assertIn("offline", Path(status["log"]).read_text(encoding="utf-8"))
        self.assertTrue(status["next_run"].startswith("2026-12-16T08:30:00"))

    def test_disable_during_sync_cannot_restore_old_schedule(self):
        self.command("enable")

        def finish(plan, emit):
            self.command("disable")
            return {"ok": True}

        with patch.object(auto.time, "time", return_value=auto._read()["due"]), \
                patch.object(auto, "_sync", side_effect=finish):
            self.assertEqual(auto.run_due(), 0)
        self.assertFalse(self.command("status")["enabled"])

    def test_linux_calendar_keeps_seconds_and_local_clock(self):
        due = datetime(2026, 12, 15, 19, 23, 41, tzinfo=timezone.utc).timestamp()
        self.assertEqual(scheduler._calendar({"at": "08:30"}), "*-*-* 08:30:00")
        self.assertEqual(scheduler._calendar({"minutes": 360, "due": due}), "*-*-* 1/6:23:41 UTC")
        self.assertEqual(scheduler._calendar({"minutes": 90, "due": due}), "*-*-* *:23/30:41 UTC")

    def test_linux_failed_install_restores_timer_and_service(self):
        directory = self.root / "systemd/user"
        plan = {"at": "09:00", "unattended": False}
        with patch.dict(os.environ, XDG_CONFIG_HOME=str(self.root)), patch.object(scheduler, "_run") as run:
            scheduler._linux("enable", plan)
            previous = {file: file.read_bytes() for file in directory.iterdir()}
            run.side_effect = [None, None, RuntimeError("restart failed"), None, None]
            with self.assertRaisesRegex(RuntimeError, "restart failed"):
                scheduler._linux("enable", dict(plan, at="10:00"))
            self.assertEqual(previous, {file: file.read_bytes() for file in directory.iterdir()})


if __name__ == "__main__":
    unittest.main()
