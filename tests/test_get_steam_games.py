import unittest

from get_steam_games import parse_games_from_html


class SteamPageTests(unittest.TestCase):
    def test_extracts_json_without_greedy_matching(self):
        html = '''
        <script>
          oGamesListPage.SetGames(
            [{"name": "Game ] One", "hours_forever": "12.5", "appid": 10}]
          );
          const unrelated = ["do not include me"];
        </script>
        '''

        games = parse_games_from_html(html)

        self.assertEqual(games[0]["name"], "Game ] One")
        self.assertEqual(games[0]["appid"], 10)

    def test_missing_marker_is_reported(self):
        with self.assertRaisesRegex(ValueError, "未能"):
            parse_games_from_html("<html></html>")


if __name__ == "__main__":
    unittest.main()
