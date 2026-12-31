# 更新日志

本文件记录 Steam Inventory List 的重要变更，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## [未发布] - 2026-12-31

### 修复

- 部分商店链接失效或成就文案变化时，导出仍保留游戏。输入不可读或未识别到游戏时返回非零状态，并保留旧 CSV。

### 新增

- 在线和本地页面共用筛选、去重与导出逻辑，增加英文 CSV 表头、JSON、分钟和小数逗号解析。输出失败时保留旧文件。

## [未发布] - 2026-08-30

### 新增
- 新增 `CHANGELOG.md` 与 `ROADMAP.md`。
- README 增加文档索引。

### 说明
- 本次为文档整理，脚本与样例 CSV 未改动。

## 历史概要

- 2026-07-31 `fix: make Steam exports testable` — 导出逻辑重构为可测试结构并补充单元测试。
- 2026-07-28 `docs: standardize README structure` — 标准化 README 结构。
- 2025-09-03 数据文件更新（历史样例 CSV）。
