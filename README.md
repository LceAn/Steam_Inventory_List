# Steam Inventory List

一组用于导出和整理公开 Steam 游戏库的 Python 脚本。可以直接从个人资料页面读取游戏列表，也可以把保存的游戏库 HTML 转换成详细 CSV。

## 功能

- 从公开 Steam 个人资料提取游戏名称、App ID 和游玩时长
- 从本地 HTML 提取成就、商店链接和图片链接
- 输出带中文表头的 UTF-8 CSV
- 保留现有 CSV 作为历史样例，新生成文件默认被忽略

## 安装

```bash
git clone https://github.com/LceAn/Steam_Inventory_List.git
cd Steam_Inventory_List
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 从公开资料读取

```bash
python get_steam_games.py https://steamcommunity.com/id/your_id/
```

个人资料和游戏详情必须设为公开。脚本使用 JSON 解码器读取 `SetGames` 参数，避免页面中其他数组或游戏名称内的括号干扰解析。

## HTML 转 CSV

先将游戏库页面保存为 HTML，然后运行：

```bash
python convert.py index.html -o steam_games_full_details_chinese.csv
```

Steam 的页面类名可能调整。如果脚本提示没有找到游戏条目，需要根据最新页面结构更新 `convert.py` 中的选择器。

## 验证

```bash
python -m compileall -q get_steam_games.py convert.py tests
python -m unittest discover -s tests -v
```

## 文件说明

- `get_steam_games.py`：在线游戏列表读取
- `convert.py`：本地 HTML 到 CSV 的转换器
- `index.html`：保存的页面样例
- `steam_games*.csv`：历史导出样例
- `控制台.js`：早期浏览器控制台辅助脚本

<!-- repo-readme-standard:v1 -->
## 仓库维护信息

- 项目类型：数据导出工具
- 当前状态：维护中
- 可见性：public
- 维护节奏：Steam 页面结构变化时更新解析器
- 相关仓库：未发现功能相同、可直接合并的仓库
- 许可：当前仓库没有根目录 `LICENSE`，再分发前需先确认许可边界
- 维护边界：CSV 样例可能包含个人游戏数据，公开前应复核；归档、删除或历史重写需单独确认

---

## 文档

- [CHANGELOG.md](CHANGELOG.md) — 更新日志
- [ROADMAP.md](ROADMAP.md) — 未来更新计划
