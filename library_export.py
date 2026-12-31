"""Shared parsing, filtering and lossless JSON or spreadsheet-friendly CSV export."""
import csv
import json
import math
import os
from pathlib import Path
import re
import tempfile

HEADERS = {
    'app_id': 'App ID',
    'title': '游戏名称',
    'hours': '游戏时长 (小时)',
    'achievements_unlocked': '已解锁成就',
    'achievements_total': '总成就数',
    'achievement_percent': '成就完成度',
    'full_playtime_text': '原始时长文本',
    'store_link': '商店链接',
    'achievement_link': '成就链接',
    'header_image_url': '头部图片链接',
    'library_image_url': '库图片链接',
}

GAMES_MARKER = "oGamesListPage.SetGames("


def parse_games_from_html(html: str):
    """Extract the SetGames JSON argument without relying on a greedy regex."""
    marker_index = html.find(GAMES_MARKER)
    if marker_index == -1:
        raise ValueError("未能在页面上找到游戏数据")

    payload = html[marker_index + len(GAMES_MARKER):].lstrip()
    try:
        games, _ = json.JSONDecoder().raw_decode(payload)
    except json.JSONDecodeError as error:
        raise ValueError("Steam 游戏数据不是有效 JSON") from error
    if not isinstance(games, list):
        raise ValueError("Steam 游戏数据格式异常")
    return games


def playtime(raw):
    value = str(raw or "").replace("\u00a0", "").strip()
    match = re.search(r"[0-9]+(?:[.,][0-9]+)*", value)
    if not match or value.startswith("-"):
        return 0.0
    number = match[0]
    if "," in number and "." in number:
        if number.rfind(",") > number.rfind("."):
            number = number.replace(".", "").replace(",", ".")
        else:
            number = number.replace(",", "")
    elif "," in number:
        groups = number.split(",")
        number = "".join(groups) if all(len(s) == 3 for s in groups[1:]) else number.replace(",", ".")
    try:
        hours = float(number)
    except ValueError:
        return 0.0
    if not math.isfinite(hours):
        return 0.0
    if re.search(r"\bmin(?:ute)?s?\b|分钟|分鐘", value, flags=re.I):
        hours /= 60
    return round(hours, 4)


def from_payload(html):
    for source in parse_games_from_html(html):
        if not isinstance(source, dict) or not isinstance(source.get("name"), str):
            continue
        app_id = str(source.get("appid", ""))
        if not app_id.isascii() or not app_id.isdigit():
            app_id = "N/A"
        raw = source.get("hours_forever")
        record = dict.fromkeys(HEADERS, "N/A")
        record.update(app_id=app_id, title=source["name"], hours=playtime(raw),
                      full_playtime_text=str(raw or "0"), is_free=source.get("is_free") is True)
        if app_id != "N/A":
            record["store_link"] = f"https://store.steampowered.com/app/{app_id}/"
        yield record


def select(games, min_hours=0, exclude_free=False):
    """A repeated ID retains its longest recorded time. Unknown IDs stay separate."""
    best = {}
    for i, row in enumerate(games):
        if row["hours"] < min_hours or (exclude_free and row.get("is_free") is True):
            continue
        key = row["app_id"]
        if not key or key == "N/A":
            key = ("row", i)
        if key not in best or best[key]["hours"] < row["hours"]:
            best[key] = row
    return sorted(best.values(), key=lambda game: -game["hours"])


def _cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "@", "+", "-")):
        return "'" + value
    return value


def export(games, output, *, fmt="csv", language="zh"):
    if not games:
        raise ValueError("没有匹配的游戏，保留已有文件。")
    path = Path(output)
    temporary = None
    try:
        encoding = "utf-8-sig" if fmt == "csv" else "utf-8"
        with tempfile.NamedTemporaryFile(mode="w", encoding=encoding, newline="",
                                         dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            if fmt == "json":
                json.dump(games, stream, ensure_ascii=False, allow_nan=False, indent=2)
                stream.write("\n")
            else:
                writer = csv.writer(stream)
                writer.writerow(HEADERS.values() if language == "zh" else HEADERS)
                for row in games:
                    writer.writerow([_cell(row[key]) for key in HEADERS])
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def add_options(parser):
    parser.add_argument("-o", "--output", type=Path, help="保存文件路径")
    parser.add_argument("--format", choices=("csv", "json"), default="csv")
    parser.add_argument("--language", choices=("zh", "en"), default="zh", help="CSV 表头语言")
    parser.add_argument("--min-hours", type=float, default=0)
    parser.add_argument("--exclude-free", action="store_true", help="只过滤明确标记为免费的游戏")


def selected(games, args):
    if not math.isfinite(args.min_hours) or args.min_hours < 0:
        raise ValueError("时长下限需要是非负有限数。")
    rows = select(games, args.min_hours, args.exclude_free)
    if not rows:
        raise ValueError("没有匹配的游戏，保留已有文件。")
    return rows
