import argparse
import csv
from pathlib import Path
import library_export as library
import re
from bs4 import BeautifulSoup

DEFAULT_INPUT = 'index.html'
DEFAULT_OUTPUT = 'steam_games_full_details_chinese.csv'

# Steam 页面改版时，先检查游戏行，再核对各字段的类名。
GAME_ROW_CLASS = '_2-pQFn1G7dZ7667rrakcU3'
TITLE_CLASS = '_22awlPiAoaZjQMqxJhp-KP'
PLAYTIME_CLASS = '_26nl3MClDebGDV7duYjZVn'
ACHIEVEMENTS_CLASS = '_1YRRMk6X7vrOL-02K-q1pf'
STORE_CLASS = '_1bAC6eBHy0MpRWrwTkgT9o'
ACHIEVEMENT_LINK_CLASS = '_3eZMLQT-bjZ0EhBSvQlDQ0'
PROGRESS_CLASS = '_3szjUMH5QeRwtXAsLRcWt9'


def parse_game_data(html_content):
    """
    解析HTML，提取所有可用的详细信息，包括链接和图片地址。
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    games_data = []

    game_rows = soup.find_all('div', class_=GAME_ROW_CLASS)

    if not game_rows:
        if library.GAMES_MARKER in html_content:
            return list(library.from_payload(html_content))
        return []

    print(f"✅ 找到 {len(game_rows)} 个游戏条目，正在进行全量信息提取...")

    for row in game_rows:
        try:
            # 使用 .get() 和三元运算符来优雅地处理可能不存在的元素
            # 定义一个辅助函数来简化查找过程
            def find_text(tag, class_name):
                element = row.find(tag, class_=class_name)
                return element.text.strip() if element else 'N/A'

            def find_attr(tag, class_name, attr):
                element = row.find(tag, class_=class_name) if class_name else row.find(tag, attrs={attr: True})
                return element.get(attr, 'N/A') if element else 'N/A'

            # 提取数据
            name = find_text('a', TITLE_CLASS)
            
            full_playtime_text = find_text('span', PLAYTIME_CLASS)
            hours = library.playtime(full_playtime_text)

            achievement_text = find_text('span', ACHIEVEMENTS_CLASS)
            achievements_unlocked, achievements_total = ('0', '0')
            counts = re.search(r'(\d+)\s*/\s*(\d+)', achievement_text)
            if counts:
                achievements_unlocked, achievements_total = counts.groups()

            store_link = find_attr('a', STORE_CLASS, 'href')
            match_app = re.search(r'/app/(\d+)(?:[/?#]|$)', store_link)
            app_id = match_app.group(1) if match_app else 'N/A'

            achievement_link = find_attr('a', ACHIEVEMENT_LINK_CLASS, 'href')
            
            header_image_url = find_attr('img', '', 'src') # img标签没有特定class
            library_image_url = find_attr('source', '', 'srcset') # source标签没有特定class

            # 提取成就完成度百分比
            percent_div = row.find('div', class_=PROGRESS_CLASS)
            achievement_percent = '0.0'
            if percent_div and percent_div.get('style'):
                style_text = percent_div['style']
                match_percent = re.search(r'--percent:\s*([\d\.]+)', style_text)
                if match_percent:
                    achievement_percent = match_percent.group(1)
            
            games_data.append({
                'app_id': app_id,
                'title': name,
                'hours': hours,
                'full_playtime_text': full_playtime_text,
                'achievements_unlocked': achievements_unlocked,
                'achievements_total': achievements_total,
                'achievement_percent': achievement_percent,
                'store_link': store_link,
                'achievement_link': achievement_link,
                'header_image_url': header_image_url,
                'library_image_url': library_image_url,
            })
        except Exception as e:
            print(f"⚠️ 警告: 解析某个游戏条目时出错，已跳过。错误: {e}")

    return games_data


def save_to_csv(data, filename):
    if data:
        library.export(library.select(data), filename)


def main(argv=None):
    parser = argparse.ArgumentParser(description="导出保存的 Steam 游戏页面。")
    parser.add_argument("input", nargs="?", type=Path, default=Path(DEFAULT_INPUT))
    library.add_options(parser)
    args = parser.parse_args(argv)
    output = args.output or Path(DEFAULT_OUTPUT).with_suffix("." + args.format)
    try:
        if (args.input.resolve() == output.resolve() or
                (output.exists() and args.input.samefile(output))):
            raise ValueError("输出文件不能覆盖输入页面。")
        games = parse_game_data(args.input.read_text(encoding="utf-8-sig"))
        rows = library.selected(games, args)
        library.export(rows, output, fmt=args.format, language=args.language)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"导出失败: {error}\n")
    print(f"读取 {len(games)} 条，去重和筛选后导出 {len(rows)} 条至 {output}")


if __name__ == "__main__":
    main()
