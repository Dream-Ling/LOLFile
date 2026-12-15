# -*- coding: utf-8 -*-
"""
champions/ 所有英雄页面: 装备卡片添加跳转链接到 items/ 详情页
  - src中的装备ID → item_pages.json 映射精准定位文件
  - 图标+名称包进 <a class="item-jump">, 序号保留在外
  - 注入悬停样式(名称/图标边框变金)
  - 幂等: 已含 item-jump 的跳过
"""
import os
import re
import json

BASE = os.path.dirname(os.path.abspath(__file__))
CHAMP_DIR = os.path.join(BASE, "champions")

with open(os.path.join(BASE, "item_pages.json"), encoding="utf-8") as f:
    item_pages = json.load(f)  # id -> filename

# <img class="item-ico" src="../assets/item/{id}.png" ...><span class="item-name">name</span>
PAT = re.compile(
    r'(<div class="item-card"><span class="item-num">\d+</span>)'
    r'<img class="item-ico" src="[^"]*?/item/(\d+)\.png"([^>]*)>'
    r'<span class="item-name">([^<]+)</span></div>'
)

CSS = """  .item-jump { display:flex; align-items:center; gap:8px; text-decoration:none; }
  .item-jump:hover .item-name { color:var(--gold); }
  .item-jump:hover .item-ico { border-color:var(--gold); box-shadow:0 0 8px rgba(200,170,110,0.4); }
"""

def main():
    files = stats = {"f": 0, "linked": 0, "miss": {}}
    for fname in sorted(os.listdir(CHAMP_DIR)):
        if not fname.endswith(".html"):
            continue
        path = os.path.join(CHAMP_DIR, fname)
        html = open(path, encoding="utf-8").read()
        orig = html

        # 注入CSS(一次性)
        if ".item-jump {" not in html:
            html = html.replace("  .item-name { font-size:0.88em; color:var(--text); }",
                                "  .item-name { font-size:0.88em; color:var(--text); }\n" + CSS, 1)

        def repl(m):
            head, iid, img_rest, name = m.group(1), m.group(2), m.group(3), m.group(4)
            page = item_pages.get(iid)
            if not page:
                stats["miss"][iid] = stats["miss"].get(iid, 0) + 1
                return m.group(0)
            stats["linked"] += 1
            return ('{h}<a class="item-jump" href="../items/{p}" title="查看{name}装备详情">'
                    '<img class="item-ico" src="../assets/item/{i}.png"{r}>'
                    '<span class="item-name">{n}</span></a></div>').format(
                        h=head, p=page, name=name, i=iid, r=img_rest, n=name)

        html = PAT.sub(repl, html)

        if html != orig:
            open(path, "w", encoding="utf-8").write(html)
            stats["f"] += 1

    print("更新文件数:", stats["f"])
    print("添加跳转的装备卡片:", stats["linked"])
    print("ID未映射:", stats["miss"] if stats["miss"] else "无")

    # 校验: 跳转目标全部存在
    bad = set()
    total = 0
    for fname in os.listdir(CHAMP_DIR):
        if not fname.endswith(".html"):
            continue
        h = open(os.path.join(CHAMP_DIR, fname), encoding="utf-8").read()
        for m in re.finditer(r'href="\.\./items/([^"]+)"', h):
            total += 1
            if not os.path.exists(os.path.join(BASE, "items", m.group(1))):
                bad.add(m.group(1))
    print("装备跳转总数:", total, "| 指向不存在:", len(bad), sorted(bad)[:5] if bad else "")

if __name__ == "__main__":
    main()
