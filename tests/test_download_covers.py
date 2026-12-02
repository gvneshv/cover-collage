import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import download_covers


class DownloadCoversTests(unittest.TestCase):
    def test_safe_filename_replaces_invalid_characters(self):
        self.assertEqual(download_covers.safe_filename('A/B: "Game"'), "A_B_ _Game_")

    def test_load_games_skips_comments_and_duplicate_titles(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            games_file = Path(temp_dir) / "games.txt"
            games_file.write_text("Doom\n# note\ndoom\nPortal 2\n", encoding="utf-8")
            with patch.object(download_covers, "GAMES_FILE", games_file):
                self.assertEqual(download_covers.load_games(), ["Doom", "Portal 2"])

    @patch("download_covers.requests.get")
    def test_search_steam_returns_normalized_exact_title(self, get):
        response = Mock()
        response.json.return_value = {
            "items": [
                {"id": 1, "name": "Portal Stories: Mel"},
                {"id": 2, "name": "Portal 2"},
            ]
        }
        get.return_value = response

        self.assertEqual(download_covers.search_steam("Portal 2"), {"id": 2, "name": "Portal 2"})

    @patch("download_covers.requests.get")
    def test_search_steam_rejects_nonmatching_first_result(self, get):
        response = Mock()
        response.json.return_value = {"items": [{"id": 1, "name": "Portal Stories: Mel"}]}
        get.return_value = response

        self.assertIsNone(download_covers.search_steam("Portal 2"))

    @patch("download_covers.time.sleep")
    @patch("download_covers.download_one")
    def test_download_games_writes_report_and_reports_progress(self, download_one, sleep):
        download_one.return_value = ("Doom", "not_found", "")
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            progress = []
            rows = download_covers.download_games(
                ["Doom"],
                root / "covers",
                root / "report.csv",
                lambda *values: progress.append(values),
            )
            self.assertEqual(rows, [("Doom", "not_found", "")])
            self.assertTrue((root / "report.csv").exists())
            self.assertEqual(progress, [(1, 1, "Doom", "not_found")])


if __name__ == "__main__":
    unittest.main()
