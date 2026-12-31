# Steam Inventory List

> 将公开的 Steam 游戏库导出并整理为 CSV。

[![CI](https://github.com/LceAn/Steam_Inventory_List/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/Steam_Inventory_List/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.11](https://img.shields.io/badge/python-3.11-3776ab.svg)

[English](README.md) · 简体中文

两个用于把公开 Steam 个人资料整理成结构化数据的小型 Python 脚本。`get_steam_games.py` 读取个人资料的“所有游戏”页面，按游玩时长从高到低打印每款游戏的名称、App ID 和总时长；`convert.py` 解析保存下来的 Steam 游戏库页面，把成就、链接和图片地址导出为 CSV。

`convert.py` 退出码为 1 时，检查输入是否为可读的 UTF-8 文件，保存前是否已经加载游戏列表。先核对 `GAME_ROW_CLASS`，再核对脚本顶部的字段类名。没有识别到游戏时会保留原 CSV。

## 两种入口共用导出选项

两种命令都接受 `--min-hours 2 --language en -o library.csv` 或 `--format json -o library.json`。例如运行 `python convert.py index.html --format json -o library.json` 可导出仓库样例。离线页中找不到游戏行时，会再检查内嵌的 `SetGames` 数据。在线入口默认仍输出到控制台。

按 App ID 去重，保留时长最长的记录，缺少 ID 的游戏分开保留。`--exclude-free` 仅移除明确标记 `is_free: true` 的条目，未知价格继续保留。CSV 会为可能被表格软件识别为公式的文本加单引号，JSON 保留原始名称。完整写入后再替换文件，空结果保留原文件。

## 功能特性

- 从公开个人资料（`/games/?tab=all`）读取游戏名称、App ID 和游玩时长，并按游玩时长降序排列。
- 使用 `json.JSONDecoder.raw_decode` 解析 `oGamesListPage.SetGames(...)` 参数，游戏名称里的括号或页面上的其他数组不会干扰解析。
- 将保存的游戏库页面转换为 CSV，包含 App ID、名称、时长、已解锁成就、总成就数、成就完成度、原始时长文本、商店链接、成就链接、头部图片链接和库图片链接。
- CSV 以带 BOM 的 UTF-8（`utf-8-sig`）写入，中文表头和游戏名称可直接用 Excel 正常打开。
- 单条记录解析失败时打印警告并跳过，不中断整次导出。
- 仓库内附带一份保存的页面样例（`index.html`）和四份导出样例；新生成的 `steam_games*.csv` 已被 git 忽略。

## 快速开始

需要 Python 3.11（CI 使用的版本）以及 `requirements.txt` 中的依赖（`beautifulsoup4>=4.12,<5`、`requests>=2.31,<3`）。

```bash
git clone https://github.com/LceAn/Steam_Inventory_List.git
cd Steam_Inventory_List
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 使用

### 从公开资料读取

```bash
python get_steam_games.py https://steamcommunity.com/id/your_id/
```

- `profile_url`（必填，位置参数）：公开 Steam 社区个人资料的完整 URL。末尾的 `/` 可省略，脚本实际请求的是 `<profile_url>/games/?tab=all`。
- 个人资料和游戏详情都必须设为公开。请求使用桌面浏览器 User-Agent，超时时间为 15 秒。
- 默认在控制台打印名称、App ID、游玩小时数和总数。传入 `-o` 可保存到文件。

如果页面中没有 `oGamesListPage.SetGames(` 标记，脚本会提示未找到游戏数据。常见原因是资料未公开、URL 有误，或者 Steam 调整了页面结构。

### 将保存的页面转换为 CSV

1. 在 Steam 打开游戏列表页面，将页面另存为 HTML 并作为输入文件。仓库里的 `index.html` 就是这样一份页面样例。
2. 运行：

```bash
python convert.py index.html -o steam_games_full_details_chinese.csv
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `input` | `index.html` | 位置参数；输入的 HTML 文件 |
| `-o`, `--output` | `steam_games_full_details_chinese.csv` | 输出的 CSV 文件路径 |

数据行按游玩时长降序排列。CSV 列（表头为中文）：

| 列名 | 内容 |
| --- | --- |
| `App ID` | 从商店链接解析出的 Steam App ID，缺失时为 `N/A` |
| `游戏名称` | 游戏名称 |
| `游戏时长 (小时)` | 从时长文本解析出的游玩小时数 |
| `已解锁成就` | 已解锁成就数 |
| `总成就数` | 成就总数 |
| `成就完成度` | 从进度条 `--percent` 样式读取的完成百分比 |
| `原始时长文本` | 页面上的原始时长文本 |
| `商店链接` | 商店页面 URL |
| `成就链接` | 成就页面 URL |
| `头部图片链接` | 头部图片 URL |
| `库图片链接` | 游戏库封面图 URL |

缺失字段写入 `N/A` 或 `0.0`。若没有找到任何游戏条目，脚本会打印错误且不写文件。Steam 会不定期调整页面类名，届时需要更新 `convert.py` 中的选择器。控制台输出与 CSV 表头均为中文。

## 项目结构

```
Steam_Inventory_List/
├── get_steam_games.py      # 读取公开资料并打印游戏列表
├── convert.py              # 将保存的游戏库 HTML 转换为 CSV
├── index.html              # 保存的游戏库页面样例
├── 控制台.js                # 早期的浏览器控制台辅助脚本，用于复制列表 DOM
├── steam_games*.csv        # 随仓库提供的导出样例
├── tests/                  # unittest 测试
├── requirements.txt
├── CHANGELOG.md
└── ROADMAP.md
```

仓库中已提交的 `steam_games*.csv` 是从作者本人游戏库导出的样例，仅用于展示格式。

## 测试

```bash
python -m compileall -q get_steam_games.py convert.py tests
python -m unittest discover -s tests -v
```

单元测试覆盖从 `SetGames` 脚本片段中提取 JSON，以及解析一条最简游戏记录。CI 在 Python 3.11 上执行同样的命令。

## 文档

- [CHANGELOG.md](CHANGELOG.md) — 更新日志
- [ROADMAP.md](ROADMAP.md) — 未来更新计划

## 许可证

MIT，详见 [LICENSE](LICENSE)。
