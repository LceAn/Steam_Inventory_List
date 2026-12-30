import unittest

from convert import parse_game_data


class ConvertTests(unittest.TestCase):
    def test_parses_minimal_game_row(self):
        html = '''
        <div class="_2-pQFn1G7dZ7667rrakcU3">
          <a class="_22awlPiAoaZjQMqxJhp-KP">Example Game</a>
          <span class="_26nl3MClDebGDV7duYjZVn">1,234.5 小时</span>
          <a class="_1bAC6eBHy0MpRWrwTkgT9o" href="https://store.steampowered.com/app/42/example"></a>
        </div>
        '''

        games = parse_game_data(html)

        self.assertEqual(games[0]["app_id"], "42")
        self.assertEqual(games[0]["title"], "Example Game")
        self.assertEqual(games[0]["hours"], 1234.5)

    def test_unusual_link_and_achievement_label_preserve_game(self):
        html = """
        <div class="_2-pQFn1G7dZ7667rrakcU3">
          <a class="_22awlPiAoaZjQMqxJhp-KP">Demo</a>
          <a class="_1bAC6eBHy0MpRWrwTkgT9o" href="/app/unknown/"></a>
          <span class="_1YRRMk6X7vrOL-02K-q1pf">2 / 4 / bonus</span>
          <img src="header.jpg"><source srcset="cover.jpg">
        </div>
        """
        item, = parse_game_data(html)
        self.assertEqual(item["title"], "Demo")
        self.assertEqual(item["app_id"], "N/A")
        self.assertEqual(item["header_image_url"], "header.jpg")
        self.assertEqual(item["library_image_url"], "cover.jpg")

    def test_no_rows_returns_failure_and_preserves_output(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp, "blank.html")
            source.write_text("<html></html>", encoding="utf-8")
            output = Path(tmp, "library.csv")
            output.write_bytes(b"previous")
            for path in (source, Path(tmp, "missing.html")):
                run = subprocess.run([sys.executable, "convert.py", str(path), "-o", str(output)],
                                     capture_output=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertEqual(output.read_bytes(), b"previous")


if __name__ == "__main__":
    unittest.main()
