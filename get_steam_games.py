#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import csv
import requests

import library_export as library
from library_export import GAMES_MARKER, parse_games_from_html  # Preserve existing imports.


def fetch_games(profile_url):
    games_url = profile_url.rstrip("/") + "/games/?tab=all"
    response = requests.get(games_url, headers={"User-Agent": "Mozilla/5.0 SteamLibraryExport"}, timeout=15)
    response.raise_for_status()
    return list(library.from_payload(response.text))


def get_games_list(profile_url: str):
    """Keep the original public return shape for existing Python users."""
    try:
        rows = library.select(fetch_games(profile_url))
    except (requests.RequestException, ValueError) as error:
        print(f"获取游戏失败: {error}")
        return None
    return [{"appid": int(g["app_id"]) if g["app_id"].isdigit() else None,
             "name": g["title"], "hours": g["hours"]} for g in rows]


def main(argv=None):
    parser = argparse.ArgumentParser(description="读取公开 Steam 个人资料并导出游戏。")
    parser.add_argument("profile_url")
    library.add_options(parser)
    args = parser.parse_args(argv)
    try:
        rows = library.selected(fetch_games(args.profile_url), args)
        if args.output:
            library.export(rows, args.output, fmt=args.format, language=args.language)
            print(f"已导出 {len(rows)} 款游戏至 {args.output}")
        elif args.format == "json":
            import json
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            for row in rows:
                print(f"{row['app_id']:>8}  {row['title']:<50} | {row['hours']:>7.2f} 小时")
            print(f"共 {len(rows)} 款游戏。")
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"获取或导出失败: {error}\n")


if __name__ == "__main__":
    main()
