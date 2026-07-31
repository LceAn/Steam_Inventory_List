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


if __name__ == "__main__":
    unittest.main()
