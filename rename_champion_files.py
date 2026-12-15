# -*- coding: utf-8 -*-
"""
按英雄上线时间排序 champions/ 目录下的HTML文件
文件名格式: NNN_英雄名.html（序号按上线年份排序）
排序规则:
  1. 主排序: 上线年份（来自 champion_data.py，与英雄页面显示一致）
  2. 年内排序: 2013年及以后按实际上线先后（KNOWN_ORDER），
     早期年份按拼音/字母顺序
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champion_data import CHAMPIONS

BASE = os.path.dirname(os.path.abspath(__file__))
CHAMP_DIR = os.path.join(BASE, "champions")

# 2013年及以后英雄的年内实际上线顺序（英文名）
KNOWN_ORDER = [
    # 2013
    "Thresh", "Quinn", "Zac", "Lissandra", "Aatrox", "Lucian", "Jinx", "Yasuo",
    # 2014
    "Velkoz", "Braum", "Gnar", "Azir", "Kalista", "RekSai",
    # 2015
    "Bard", "Ekko", "TahmKench", "Kindred", "Illaoi",
    # 2016
    "Jhin", "AurelionSol", "Taliyah", "Kled", "Ivern", "Camille",
    # 2017
    "Rakan", "Xayah", "Kayn", "Ornn", "Zoe",
    # 2018
    "Kaisa", "Pyke", "Neeko",
    # 2019
    "Sylas", "Yuumi", "Qiyana", "Senna", "Aphelios",
    # 2020
    "Sett", "Lillia", "Yone", "Samira", "Seraphine", "Rell",
    # 2021
    "Viego", "Gwen", "Akshan", "Vex",
    # 2022
    "Zeri", "Renata", "Belveth", "Nilah", "KSante",
    # 2023
    "Milio", "Naafiri", "Briar", "Hwei",
    # 2024
    "Smolder", "Aurora", "Ambessa",
    # 2025
    "Mel", "Yunara", "Zaahen",
    # 2026
    "Locke",
]
KNOWN_INDEX = {en: i for i, en in enumerate(KNOWN_ORDER)}

# 中文名 -> 英雄数据
info = {}
for c in CHAMPIONS:
    if c["name"] not in info:
        info[c["name"]] = c


def strip_prefix(name):
    """去掉已有的 NNN_ 前缀，保证脚本可重复执行"""
    return re.sub(r"^\d{3}_", "", name)


def sort_key(name):
    c = info.get(name)
    if c is None:
        return (9999, 900000, name)
    year_match = re.sub(r"\D", "", str(c.get("release", "")))
    year = int(year_match) if year_match else 9999
    en = c.get("en", "")
    ki = KNOWN_INDEX.get(en, 500000)
    return (year, ki, name)


def main():
    files = [f for f in os.listdir(CHAMP_DIR) if f.endswith(".html")]
    names = [strip_prefix(f[:-5]) for f in files]

    unmatched = [n for n in names if n not in info]
    if unmatched:
        print("[警告] 以下文件在 champion_data.py 中未找到，排到最后:")
        for n in unmatched:
            print("  -", n)

    ordered = sorted(names, key=sort_key)

    # 预览排序结果
    print("\n===== 排序预览 =====")
    for i, name in enumerate(ordered, 1):
        c = info.get(name, {})
        print("{:03d}  {}  ({} {})".format(i, name, c.get("release", "?"), c.get("en", "")))

    # 执行重命名（先改为临时名避免冲突）
    print("\n===== 重命名 =====")
    temp_renames = []
    final_renames = []
    for i, name in enumerate(ordered, 1):
        old = os.path.join(CHAMP_DIR, name + ".html")
        if not os.path.exists(old):
            # 可能已带前缀
            for f in files:
                if strip_prefix(f[:-5]) == name:
                    old = os.path.join(CHAMP_DIR, f)
                    break
        tmp = os.path.join(CHAMP_DIR, "__tmp_{}.html".format(i))
        if os.path.exists(old):
            os.rename(old, tmp)
            temp_renames.append((tmp, name, i))

    for tmp, name, i in temp_renames:
        new = os.path.join(CHAMP_DIR, "{:03d}_{}.html".format(i, name))
        os.rename(tmp, new)
        print("{:03d}_{}.html".format(i, name))

    print("\n共重命名 {} 个文件".format(len(temp_renames)))


if __name__ == "__main__":
    main()
