# Steam Inventory List

> Export and organize a public Steam game library as CSV.

[![CI](https://github.com/LceAn/Steam_Inventory_List/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/Steam_Inventory_List/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.11](https://img.shields.io/badge/python-3.11-3776ab.svg)

English · [简体中文](README.zh-CN.md)

Two small Python scripts for turning a public Steam profile into structured data. `get_steam_games.py` reads the "all games" page of a profile and prints every game with its App ID and total playtime, sorted by hours. `convert.py` parses a saved copy of the Steam library page and writes achievements, links and image URLs to a CSV file.

If `convert.py` exits with code 1, confirm that the input is readable UTF-8 and contains game rows after the page finishes loading. Check `GAME_ROW_CLASS` first, then compare the field classes at the top of the script. An empty extraction leaves the existing CSV intact.

## Export and compare libraries

Both commands accept `--min-hours 2 --language en -o library.csv` or `--format json -o library.json`. For example, run `python convert.py index.html --format json -o library.json` to export the included snapshot. The saved-page reader also recognizes embedded `SetGames` data. The online entry point still prints results by default.

Rows with the same App ID retain the longest playtime. Missing IDs remain separate. `--exclude-free` only removes explicit `is_free: true` records. Unknown prices are retained. CSV protects formula-like cells by prefixing an apostrophe. JSON preserves the original titles. Files are replaced after a successful write and empty results leave the old file untouched.

## Features

- Read game name, App ID and playtime hours from a public profile (`/games/?tab=all`), sorted by playtime in descending order.
- Parse the `oGamesListPage.SetGames(...)` payload with `json.JSONDecoder.raw_decode`, so brackets in game names or unrelated arrays on the page do not break parsing.
- Convert a saved library page to CSV with App ID, title, hours, achievements unlocked and total, completion percentage, original playtime text, store link, achievement link, header image URL and library image URL.
- Write CSV as UTF-8 with BOM (`utf-8-sig`), so Chinese headers and titles open correctly in Excel.
- Skip an entry that fails to parse with a warning instead of aborting the whole export.
- Include a saved library page (`index.html`) and four sample exports for reference; newly generated `steam_games*.csv` files are git-ignored.

## Quick Start

Requires Python 3.11 (the version used in CI) and the packages in `requirements.txt` (`beautifulsoup4>=4.12,<5`, `requests>=2.31,<3`).

```bash
git clone https://github.com/LceAn/Steam_Inventory_List.git
cd Steam_Inventory_List
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Read a public profile

```bash
python get_steam_games.py https://steamcommunity.com/id/your_id/
```

- `profile_url` (required, positional): full URL of a public Steam Community profile. A trailing `/` is optional; the script requests `<profile_url>/games/?tab=all`.
- Both the profile and its game details must be public. The request sends a desktop browser User-Agent and uses a 15-second timeout.
- The default console view includes App ID, title, hours and the game count. Pass `-o` to save the result.

If the page does not contain the `oGamesListPage.SetGames(` marker, the script reports that no game data was found. This usually means the profile is not public, the URL is wrong, or Steam has changed the page structure.

### Convert a saved page to CSV

1. Open the game list on Steam, save the page as HTML and use that file as input. The `index.html` in this repository is a sample of such a saved page.
2. Run:

```bash
python convert.py index.html -o steam_games_full_details_chinese.csv
```

| Argument | Default | Description |
| --- | --- | --- |
| `input` | `index.html` | Positional; input HTML file |
| `-o`, `--output` | `steam_games_full_details_chinese.csv` | Path of the CSV file to write |

Rows are sorted by playtime in descending order. Columns (headers are written in Chinese):

| Column | Content |
| --- | --- |
| `App ID` | Steam app ID, parsed from the store link, or `N/A` |
| `游戏名称` | Game title |
| `游戏时长 (小时)` | Playtime in hours, parsed from the playtime text |
| `已解锁成就` | Unlocked achievements |
| `总成就数` | Total achievements |
| `成就完成度` | Completion percentage read from the progress bar `--percent` style |
| `原始时长文本` | Original playtime string from the page |
| `商店链接` | Store page URL |
| `成就链接` | Achievements page URL |
| `头部图片链接` | Header image URL |
| `库图片链接` | Library cover image URL |

Missing fields are written as `N/A` or `0.0`. If no game rows are found, the script prints an error and writes no file. Steam changes its CSS class names from time to time; when that happens, update the class selectors in `convert.py`. Console messages and the default CSV headers are in Chinese.

## Project Structure

```
Steam_Inventory_List/
├── get_steam_games.py      # read a public profile and print the game list
├── convert.py              # convert saved library HTML to CSV
├── index.html              # sample saved library page
├── 控制台.js                # early browser-console helper for copying the list DOM
├── steam_games*.csv        # tracked sample exports
├── tests/                  # unittest suite
├── requirements.txt
├── CHANGELOG.md
└── ROADMAP.md
```

The tracked `steam_games*.csv` files are exports from the author's own library; treat them as format examples.

## Testing

```bash
python -m compileall -q get_steam_games.py convert.py tests
python -m unittest discover -s tests -v
```

The unit tests cover JSON extraction from a sample `SetGames` script block and parsing of a minimal game row. CI runs the same commands on Python 3.11.

## Documentation

- [CHANGELOG.md](CHANGELOG.md) — release history
- [ROADMAP.md](ROADMAP.md) — planned changes

## License

MIT — see [LICENSE](LICENSE).
