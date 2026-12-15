# -*- coding: utf-8 -*-
"""
为 champions/ 下所有英雄页面的人物关系增强:
  1. 每条关系中提到的英雄名 → 金色跳转链接(跳到对应英雄页面)
  2. 每条关系前插入首个相关英雄的圆形头像(点击头像也可跳转)
  3. 幂等: 已处理的标记跳过, 重复运行结果不变
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
CHAMP_DIR = os.path.join(BASE, "champions")
CDN = "https://ddragon.leagueoflegends.com/cdn/16.17.1/img/champion/{}.png"

sys.path.insert(0, BASE)
from champion_data import CHAMPIONS

# 中文名 -> 英文名
name2en = {}
for c in CHAMPIONS:
    name2en.setdefault(c["name"], c["en"])

# 目录文件名: 名称 -> NNN_名称.html
name2file = {}
for f in os.listdir(CHAMP_DIR):
    m = re.match(r"^(\d{3})_(.+)\.html$", f)
    if m and m.group(2) in name2en:
        name2file[m.group(2)] = f

# 文案中的别名 -> 标准名
ALIAS = {
    "阿卡莉": "阿卡丽",
    "奥瑞利安·索尔": "奥瑞利安索尔",
}

# 全部可匹配名称(标准名+别名), 按长度降序避免"洛"误配"洛克"
match_names = sorted(set(list(name2file.keys()) + list(ALIAS.keys())), key=len, reverse=True)

def find_matches(text):
    """返回 [(start, end, 标准名)] 非重叠匹配"""
    spans = []
    taken = []
    for name in match_names:
        start = 0
        while True:
            idx = text.find(name, start)
            if idx == -1:
                break
            end = idx + len(name)
            if not any(idx < e and s < end for s, e in taken):
                real = ALIAS.get(name, name)
                spans.append((idx, end, real))
                taken.append((idx, end))
            start = idx + 1
    spans.sort()
    return spans


def link_text(text):
    """把文本中的英雄名包上跳转链接"""
    spans = find_matches(text)
    if not spans:
        return text, None
    out = []
    last = 0
    first = spans[0][2]
    for s, e, real in spans:
        out.append(text[last:s])
        out.append('<a class="rel-link" href="{}">{}</a>'.format(name2file[real], text[s:e]))
        last = e
    out.append(text[last:])
    return "".join(out), first


CSS = """  .rel-avatar { width:42px; height:42px; border-radius:50%; border:2px solid rgba(200,170,110,0.3); object-fit:cover; flex-shrink:0; transition:all 0.3s; background:#1e2328; }
  .rel-avatar:hover { border-color:var(--gold); box-shadow:0 0 10px rgba(200,170,110,0.4); transform:scale(1.08); }
  .rel-link { color:#5dade2; text-decoration:none; font-weight:600; border-bottom:1px dashed rgba(93,173,226,0.5); transition:all 0.2s; }
  .rel-link:hover { color:#85c1e9; border-bottom-style:solid; }
"""

# 关系条目: <li class="rel-item">...rel-type...<span class="rel-desc">文本</span>
LI_PAT = re.compile(
    r'(<li class="rel-item">\s*)'
    r'(<span class="rel-type[^"]*">[^<]*</span>\s*)'
    r'<span class="rel-desc">([^<]*)</span>'
)


def process_file(path):
    with open(path, encoding="utf-8") as f:
        html = f.read()
    orig = html

    # 注入CSS(一次性)
    if ".rel-avatar {" not in html:
        html = html.replace("  .rels-list {", CSS + "  .rels-list {", 1)

    stats = {"items": 0, "linked": 0, "avatars": 0}

    def repl(m):
        head, reltype, text = m.group(1), m.group(2), m.group(3)
        stats["items"] += 1
        # 跳过已处理(文本中已含链接)
        if 'rel-link' in text:
            return m.group(0)
        new_text, first = link_text(text)
        if first is None:
            return m.group(0)
        stats["linked"] += 1
        stats["avatars"] += 1
        en = name2en[first]
        avatar = ('<a href="{f}" title="{n}"><img class="rel-avatar" src="{u}" alt="{n}" '
                  'onerror="this.remove()"></a>').format(
                      f=name2file[first], n=first, u=CDN.format(en))
        return head + avatar + reltype + '<span class="rel-desc">' + new_text + '</span>'

    html = LI_PAT.sub(repl, html)

    if html != orig:
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
    return stats


def main():
    total = {"files": 0, "items": 0, "linked": 0, "avatars": 0}
    for fname in sorted(os.listdir(CHAMP_DIR)):
        if not fname.endswith(".html"):
            continue
        st = process_file(os.path.join(CHAMP_DIR, fname))
        if st["items"]:
            total["files"] += 1
            total["items"] += st["items"]
            total["linked"] += st["linked"]
            total["avatars"] += st["avatars"]

    print("处理文件数:", total["files"])
    print("关系条目总数:", total["items"])
    print("添加链接+头像的条目:", total["linked"])
    print("无英雄名(仅背景人物)的条目:", total["items"] - total["linked"])


if __name__ == "__main__":
    main()
