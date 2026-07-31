#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import requests
import argparse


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

def get_games_list(profile_url: str):
    """
    从一个公开的Steam个人资料URL中获取并解析游戏列表。
    """
    # 1. 构造完整的“所有游戏”页面URL
    if not profile_url.endswith('/'):
        profile_url += '/'
    games_url = profile_url + "games/?tab=all"
    
    print(f"🔗 正在从以下地址获取游戏列表: {games_url}")

    # 2. 伪装成浏览器发送网络请求
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/104.0.0.0 Safari/537.36"
        }
        response = requests.get(games_url, headers=headers, timeout=15)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"❌ 获取URL时发生错误: {e}")
        return None

    try:
        games_data = parse_games_from_html(response.text)
    except ValueError as error:
        print(f"❌ 错误: {error}。")
        print("请确认个人资料公开且 URL 正确；Steam 页面结构也可能已更新。")
        return None

    # 5. 提取我们需要的信息并排序
    game_list = []
    for game in games_data:
        game_list.append({
            'name': game.get('name'),
            'hours': float(game.get('hours_forever', 0)),
            'appid': game.get('appid')
        })
        
    game_list.sort(key=lambda g: g['hours'], reverse=True)
    
    return game_list


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="从一个公开的Steam社区个人资料中获取游戏列表。")
    parser.add_argument("profile_url", help="完整的Steam个人资料URL (例如: https://steamcommunity.com/id/your_id/)")
    args = parser.parse_args()

    games = get_games_list(args.profile_url)
    
    if games:
        print("\n--- 🎮 Steam 游戏库 ---")
        for game in games:
            print(f"{game['name']:<50} | 游戏时长: {game['hours']:>7.2f} 小时")
        print(f"\n✅ 成功找到 {len(games)} 款游戏。")
