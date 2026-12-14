import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from wqb_cli.core.os_alphas import field_usage, sync_os

ACCOUNT = {"user": {"id": "owner"}}
FIRST = {
    "id": "first",
    "status": "ACTIVE",
    "dateSubmitted": "2024-04-01T03:59:59Z",
    "settings": {"region": "USA", "delay": 1},
    "regular": {"code": 'rank(close + close) /* volume */ + open_alt // volume\n"volume"'},
}
SECOND = {
    "id": "second",
    "status": "ACTIVE",
    "dateSubmitted": "2024-04-01T04:00:00Z",
    "settings": {"region": "GLB", "delay": 0},
    "selection": "rank(open)",
    "combo": {"code": "volume + close"},
}


class OsAlphasTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "os.sqlite3"

    @patch("wqb_cli.core.os_alphas._get")
    def test_local_quarters_count_whole_fields_once_and_include_super(self, get):
        get.side_effect = [ACCOUNT, {"count": 2, "results": [SECOND]}, {"count": 2, "results": [FIRST]}]
        result = sync_os(None, self.db, limit=1)
        self.assertEqual(result["total_alphas"], 2)
        self.assertEqual(get.call_args.args[2]["offset"], 1)
        fields = field_usage(self.db, "close,volume,open")["fields"]
        self.assertEqual(fields["close"]["count"], 2)
        self.assertEqual(fields["volume"]["by_quarter"], {"2024Q2": ["second"]})
        self.assertEqual(fields["open"]["count"], 1)
        self.assertEqual(field_usage(self.db, "close", quarter="2024Q1")["alphas_scanned"], 1)
        self.assertEqual(field_usage(self.db, "open", delay=0)["alphas_scanned"], 1)

    @patch("wqb_cli.core.os_alphas._get")
    def test_failed_refresh_rolls_back_rows_and_watermark(self, get):
        get.side_effect = [ACCOUNT, {"count": 1, "results": [FIRST]}]
        sync_os(None, self.db)
        snapshot = field_usage(self.db, "close")
        get.side_effect = [ACCOUNT, {"count": 2, "results": [SECOND]}, {"count": 2, "results": []}]
        with self.assertRaisesRegex(RuntimeError, "Incomplete"):
            sync_os(None, self.db, full=True, limit=1)
        self.assertEqual(field_usage(self.db, "close"), snapshot)
        get.side_effect = [{"user": {"id": "another"}}]
        with self.assertRaisesRegex(ValueError, "another account"):
            sync_os(None, self.db)

    @patch("wqb_cli.core.os_alphas._get")
    def test_incremental_retains_history_and_full_reconciles_deactivation(self, get):
        empty = {"count": 0, "results": []}
        get.side_effect = [ACCOUNT, {"count": 1, "results": [FIRST]}, ACCOUNT, empty, ACCOUNT, empty]
        sync_os(None, self.db, since="2024-01-01")
        refresh = sync_os(None, self.db)
        self.assertEqual(refresh["mode"], "incremental")
        self.assertEqual(refresh["total_alphas"], 1)
        self.assertEqual(sync_os(None, self.db, full=True)["total_alphas"], 0)
