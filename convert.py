import argparse
import csv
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
        print("❌ 错误: 未能找到任何游戏条目。请检查HTML文件结构。")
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
            match_hours = re.search(r'[\d,]+\.?\d*', full_playtime_text.replace(',', ''))
            hours = float(match_hours.group(0)) if match_hours else 0.0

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
    """将全量数据使用中文表头保存到CSV文件。"""
    if not data:
        print("没有可供保存的数据。")
        return

    data.sort(key=lambda x: x['hours'], reverse=True)

    # 英文键名 -> 中文表头 的映射
    headers = {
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

    with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
        # 使用headers.keys()作为fieldnames来匹配字典，使用headers.values()作为要写入的表头
        writer = csv.DictWriter(csvfile, fieldnames=headers.keys())
        
        # 写入中文表头
        writer.writerow(headers)
        
        # 写入数据行
        writer.writerows(data)

    print(f"\n🎉 完美！您的全量数据已保存到 '{filename}'。")
    print("表格已包含所有提取的信息，并使用了中文列名。")

def main():
    parser = argparse.ArgumentParser(description="将 Steam 游戏库 HTML 转换为 CSV。")
    parser.add_argument("input", nargs="?", default=DEFAULT_INPUT, help="输入 HTML 文件")
    parser.add_argument("-o", "--output", default=DEFAULT_OUTPUT, help="输出 CSV 文件")
    args = parser.parse_args()
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except (OSError, UnicodeError) as error:
        parser.exit(1, f"读取输入文件失败: {error}\n")

    parsed_data = parse_game_data(html_content)
    if not parsed_data:
        parser.exit(1, "未提取到游戏，保留已有 CSV。\n")
    save_to_csv(parsed_data, args.output)


if __name__ == '__main__':
    main()
