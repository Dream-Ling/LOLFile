# -*- coding: utf-8 -*-
"""
彻底修复英雄页面装备图片(最终版):
  1. 清除所有旧格式 item-ico 图片标签(包括嵌套>导致重复的)
  2. 每个装备只注入一张图片, 新格式onerror不含>符号, 保证幂等
  3. 映射策略: 同名优先经典装备(最小ID<700000), 仅竞技场版本时用竞技场ID
  4. EXTRA中的ID先验证存在性, 不存在则丢弃
"""
import os
import re
import json
import ssl
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
CHAMP_DIR = os.path.join(BASE, "champions")
VERSION = "16.17.1"
CDN = "https://ddragon.leagueoflegends.com/cdn/{}/img/item/{{}}.png".format(VERSION)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE


def build_item_map():
    url = "https://ddragon.leagueoflegends.com/cdn/{}/data/zh_CN/item.json".format(VERSION)
    data = json.loads(urllib.request.urlopen(url, context=ctx).read())
    valid = set(data["data"].keys())

    def rank(i):
        # 经典装备优先(0), 竞技场道具(1); 同级取小ID
        return (0, i) if i < 700000 else (1, i)

    m = {}
    for iid, v in data["data"].items():
        name = v.get("name", "").strip()
        if not name:
            continue
        i = int(iid)
        if name not in m or rank(i) < rank(m[name]):
            m[name] = i

    EXTRA = {
        "多米尼克领主的致意": 6676, "赛瑞尔达的怨恨": 6694, "塞瑞尔达的怨恨": 6694,
        "凡性的提醒": 3139, "中娅沙漏": 3157, "兰顿之兆": 3143, "振奋盔甲": 3065,
        "女妖面纱": 3102, "暗夜收割者": 4645, "灭世者的死亡之帽": 3089,
        "瑞莱的冰晶节杖": 3116, "莫雷洛秘典": 3165, "梅贾的窃魂卷": 3041,
        "炽热香炉": 3504, "钢铁烈阳之匣": 3190, "亡者的板甲": 3742,
        "亡灵板甲": 3742, "斯特拉克的挑战护手": 3053,
        "海克斯科技火箭腰带": 3152, "海妖杀手": 6672, "纳沃利迅刃": 6675,
        "玛莫提乌斯之噬": 3156, "基克的汇聚": 3109, "卢登的暴风": 4628,
        "三相之力 / 咕趟被甲": 3078, "铁板靴（对AD）": 3047,
        "水银之靴（对AP/控制）": 3111, "无尽法球": 3089, "自适应外壳": 3193,
        "绝望之力": 3089, "海妖刺客": 6672, "月石生辉": 6617,
        "鸟盾": 3190, "飓风": 3085, "攻速靴": 3006,
    }
    dropped = []
    for k, v in EXTRA.items():
        if str(v) in valid:
            m[k] = v
        else:
            dropped.append(k)
    if dropped:
        print("EXTRA中ID不存在已丢弃:", dropped)
    return m


def main():
    item_map = build_item_map()
    print("装备映射条目:", len(item_map))

    # 旧格式完整标签: onerror内嵌</span>'">
    old_tag = re.compile(r'<img class="item-ico".*?</span>\'">')
    # 残余简单标签(无嵌套>)
    simple_tag = re.compile(r'<img class="item-ico"[^>]*>')
    name_pat = re.compile(r'<span class="item-name">([^<]+)</span>')

    stats = {"files": 0, "removed": 0, "added": 0, "miss": {}}

    for fname in sorted(os.listdir(CHAMP_DIR)):
        if not fname.endswith(".html"):
            continue
        path = os.path.join(CHAMP_DIR, fname)
        with open(path, encoding="utf-8") as f:
            html = f.read()
        orig = html

        html, n1 = old_tag.subn("", html)
        html, n2 = simple_tag.subn("", html)
        stats["removed"] += n1 + n2

        def repl(m):
            name = m.group(1).strip()
            iid = item_map.get(name)
            if iid:
                stats["added"] += 1
                return ('<img class="item-ico" src="{}" alt="{}" onerror="this.remove()">'
                        .format(CDN.format(iid), name) + m.group(0))
            stats["miss"][name] = stats["miss"].get(name, 0) + 1
            return m.group(0)

        html = name_pat.sub(repl, html)

        if html != orig:
            with open(path, "w", encoding="utf-8") as f:
                f.write(html)
            stats["files"] += 1

    print("更新文件数:", stats["files"])
    print("清除旧图片标签:", stats["removed"])
    print("注入新图片:", stats["added"])
    print("未匹配装备:", stats["miss"] if stats["miss"] else "无")

    with open(os.path.join(BASE, "item_map.json"), "w", encoding="utf-8") as f:
        json.dump(item_map, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
