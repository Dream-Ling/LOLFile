# -*- coding: utf-8 -*-
"""
从Riot Data Dragon获取全英雄技能数据（中文）
并生成本地缓存文件 champion_skills.json
"""
import json
import urllib.request
import os
import time
import ssl

# 忽略SSL证书验证
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

OUTPUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "champion_skills.json")

# Data Dragon URL
VERSION_API = "https://ddragon.leagueoflegends.com/api/versions.json"
CHAMPION_DATA_URL = "https://ddragon.leagueoflegends.com/cdn/{version}/data/zh_CN/championFull.json"

def fetch_json(url):
    """获取JSON数据"""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main():
    print("正在获取Data Dragon版本列表...")
    try:
        versions = fetch_json(VERSION_API)
        latest_version = versions[0]
        print(f"最新版本: {latest_version}")
    except Exception as e:
        print(f"获取版本失败: {e}")
        latest_version = "14.24.1"
        print(f"使用默认版本: {latest_version}")

    print(f"正在获取英雄技能数据 (zh_CN)...")
    try:
        data = fetch_json(CHAMPION_DATA_URL.format(version=latest_version))
        champions = data.get("data", {})
        print(f"获取到 {len(champions)} 位英雄数据")

        # 提取技能信息
        skills_data = {}
        for en_key, champ_info in champions.items():
            spells = []
            # 被动技能
            passive = champ_info.get("passive", {})
            spells.append({
                "key": "被动",
                "name": passive.get("name", ""),
                "description": passive.get("description", ""),
                "image": f"https://ddragon.leagueoflegends.com/cdn/{latest_version}/img/passive/{passive.get('image', {}).get('full', '')}"
            })
            # Q W E R
            for spell in champ_info.get("spells", []):
                spells.append({
                    "key": spell.get("key", ""),
                    "name": spell.get("name", ""),
                    "description": spell.get("description", ""),
                    "tooltip": spell.get("tooltip", ""),
                    "image": f"https://ddragon.leagueoflegends.com/cdn/{latest_version}/img/spell/{spell.get('image', {}).get('full', '')}"
                })

            skills_data[en_key] = {
                "id": en_key,
                "name": champ_info.get("name", ""),
                "title": champ_info.get("title", ""),
                "tags": champ_info.get("tags", []),
                "partype": champ_info.get("partype", ""),
                "spells": spells,
            }
            time.sleep(0.05)  # 避免请求过快

        # 保存到本地
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(skills_data, f, ensure_ascii=False, indent=2)
        print(f"\n技能数据已保存到: {OUTPUT_FILE}")
        print(f"共 {len(skills_data)} 位英雄")

    except Exception as e:
        print(f"获取英雄数据失败: {e}")
        # 如果获取失败，创建空文件
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, ensure_ascii=False)
        print("已创建空缓存文件，将使用内置技能数据")

if __name__ == "__main__":
    main()
