import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import get_twitter_info as tool


def profile():
    data = {"userName": "alice", "followers": 1203, "statusesCount": 8,
            "favouritesCount": 9, "mediaCount": 4, "isBlueVerified": True}
    return Mock(is_redirect=False, json=Mock(return_value={"status": "success", "data": data}))


@patch.dict(os.environ, {"X_API_KEY": "old", "BLIPBIRD_API_KEY": "new"}, clear=True)
@patch.object(tool.requests, "get")
class ReportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        Path("url.txt").write_text("https://x.com/alice\n")

    def test_markdown(self, get):
        get.return_value = profile()
        with patch.object(sys, "argv", ["get_twitter_info.py", "--blipbird"]):
            tool.main()
        get.assert_called_once_with(
            "https://api.blipbird.com/twitter/user/info", headers={"X-API-Key": "new"},
            params={"userName": "alice"}, timeout=30, allow_redirects=False,
        )
        text = Path("output.md").read_text(encoding="utf-8")
        self.assertIn("1,203 | 0 | 8 | 9 | 4", text)
        self.assertIn("✅", text)

    def test_failed_second_lookup_keeps_previous_report(self, get):
        Path("url.txt").write_text("@alice\n@bob\n")
        Path("output.md").write_text("old report")
        get.side_effect = [profile(), Mock(is_redirect=True)]
        with patch.object(sys, "argv", ["get_twitter_info.py", "--blipbird"]), self.assertRaises(SystemExit):
            tool.main()
        self.assertEqual(Path("output.md").read_text(), "old report")

    def test_legacy_and_missing_credentials(self, get):
        with patch.dict(os.environ, BLIPBIRD_API_KEY=""), self.assertRaises(SystemExit):
            tool.get_twitter_info("alice", blipbird=True)
        get.assert_not_called()
        get.return_value = profile()
        tool.get_twitter_info("alice", tool.get_api_key())
        self.assertEqual(get.call_args.args[0], "https://api.twitterapi.io/twitter/user/info")
        self.assertEqual(get.call_args.kwargs["headers"], {"X-API-Key": "old"})
