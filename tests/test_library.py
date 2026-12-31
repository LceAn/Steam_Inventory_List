import contextlib
import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

import convert
import get_steam_games as online


class LibraryTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.output = Path(tmp.name, "games.csv")
        self.source = Path(tmp.name, "in.html")
        self.games = [
            {"appid": 6, "name": "Demo", "hours_forever": "40,5"},
            {"appid": 6, "name": "Demo", "hours_forever": "30.0"},
            {"appid": 3, "name": "免费", "is_free": True, "hours_forever": "2,480.75"},
            {"appid": 9, "name": "=SUM(A1)", "hours_forever": "1,040.25"},
            {"appid": 5, "name": "Other", "hours_forever": None},
        ]
        self.html = "oGamesListPage.SetGames(" + json.dumps(self.games) + ");"
        self.source.write_text(self.html, encoding="utf-8")

    def test_both_inputs_share_stable_export_and_preserve_unknown_prices(self):
        options = ["-o", str(self.output), "--language", "en", "--exclude-free", "--min-hours", "20"]
        with contextlib.redirect_stdout(io.StringIO()):
            convert.main([str(self.source), *options])
        local = self.output.read_bytes()
        with self.output.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([row["app_id"] for row in rows], ["9", "6"])
        self.assertEqual([row["hours"] for row in rows], ["1040.25", "40.5"])
        self.assertEqual(rows[0]["title"], "'=SUM(A1)")
        with patch("get_steam_games.requests.get", return_value=Mock(text=self.html)), \
             contextlib.redirect_stdout(io.StringIO()):
            online.main(["https://steamcommunity.com/id/example/", *options])
        self.assertEqual(self.output.read_bytes(), local)

    def test_json_keeps_raw_titles_and_unknown_hours(self):
        convert.main([str(self.source), "-o", str(self.output), "--format", "json"])
        data = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual([row["app_id"] for row in data], ["3", "9", "6", "5"])
        self.assertEqual(data[1]["title"], "=SUM(A1)")
        self.assertEqual(data[-1]["hours"], 0)

    def test_empty_filters_and_aliases_never_destroy_input(self):
        self.output.write_bytes(b"previous")
        for args in [["-o", str(self.output), "--min-hours", "9000"], ["-o", str(self.source)]]:
            with self.assertRaises(SystemExit) as result:
                convert.main([str(self.source), *args])
            self.assertNotEqual(result.exception.code, 0)
        self.assertEqual(self.output.read_bytes(), b"previous")
        self.assertEqual(self.source.read_text(encoding="utf-8"), self.html)

    def test_locked_destination_preserves_old_bytes_and_no_temp_residue(self):
        self.output.write_bytes(b"original")
        games = convert.parse_game_data(self.html)
        with patch("os.replace", side_effect=PermissionError("locked")), self.assertRaises(OSError):
            convert.save_to_csv(games, self.output)
        self.assertEqual(self.output.read_bytes(), b"original")
        self.assertEqual(len(list(self.output.parent.iterdir())), 2)

    def test_dom_minute_conversion_and_missing_ids_not_merged(self):
        row = ('<div class="_2-pQFn1G7dZ7667rrakcU3">'
               '<a class="_22awlPiAoaZjQMqxJhp-KP">Game</a>'
               '<span class="_26nl3MClDebGDV7duYjZVn">90 分钟</span></div>')
        self.source.write_text(row * 2, encoding="utf-8")
        convert.main([str(self.source), "-o", str(self.output), "--format", "json"])
        result = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual([g["hours"] for g in result], [1.5, 1.5])

    def test_online_empty_response_exits_with_error(self):
        with patch("get_steam_games.requests.get", return_value=Mock(text="oGamesListPage.SetGames([]);")):
            with self.assertRaises(SystemExit) as failed:
                online.main(["https://steamcommunity.com/id/demo/"])
            self.assertNotEqual(failed.exception.code, 0)
