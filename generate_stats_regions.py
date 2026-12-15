# -*- coding: utf-8 -*-
"""
补全 index.html 缺失内容(按英雄/装备独立详情页模式):
  1. stats/   25个属性机制详情页 (数据解析自 lol_item_stats_guide.html, 代表装备链接到 items/)
  2. regions/ 15个地区阵营详情页 (数据来自地图regionData+champion_data.py, 英雄链接到 champions/)
  3. 更新 index.html: 新增地区阵营网格 + 属性图鉴网格, 更新统计与工具表
"""
import os
import re
import sys
import json

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from champion_data import CHAMPIONS

# ============ 数据定义 ============

REGIONS = [
    {"key":"demacia","name":"德玛西亚","en":"Demacia","emblem":"🏛","color":"#3b7dd8","match":"德玛西亚",
     "desc":"位于符文之地西部沿海的禁魔王国，以秩序、正义、禁魔石为核心。群山环绕，与诺克萨斯长期对立。",
     "tags":["禁魔石","王权","光明哨兵","搜魔人"]},
    {"key":"noxus","name":"诺克萨斯","en":"Noxus","emblem":"⚔","color":"#c0392b","match":"诺克萨斯",
     "desc":"位于大陆东部的军事帝国，崇尚力量至上，不断扩张征服。内部暗藏黑玫瑰组织的千年阴谋。",
     "tags":["军事帝国","扩张","黑玫瑰","力量至上"]},
    {"key":"ionia","name":"艾欧尼亚","en":"Ionia","emblem":"✦","color":"#e8a87c","match":"艾欧尼亚",
     "desc":"位于东部海外的群岛之地，被称为\"初生之土\"。精神与物质领域交汇，均衡教派、影流、武僧的家园。",
     "tags":["初生之土","精神领域","均衡","武僧"]},
    {"key":"piltover","name":"皮尔特沃夫","en":"Piltover","emblem":"⚙","color":"#00b4d8","match":"皮尔特沃夫",
     "desc":"横跨大陆中部海峡的进步之城，科技与海克斯的发源地。与祖安上下相依又对立（双城之战）。",
     "tags":["海克斯科技","进步之城","议会","双城之战"]},
    {"key":"zaun","name":"祖安","en":"Zaun","emblem":"☣","color":"#2ecc71","match":"祖安",
     "desc":"皮尔特沃夫正下方的地下城，炼金与污染的温床。疯狂科学、地下角斗、化学贸易的聚集地。",
     "tags":["炼金","污染","地下城","疯狂科学"]},
    {"key":"freljord","name":"弗雷尔卓德","en":"Freljord","emblem":"❄","color":"#74b9ff","match":"弗雷尔卓德",
     "desc":"大陆北部的冰封冻土，三部落（阿瓦罗萨、凛冬之爪、霜卫）纷争不断，半神与兽灵行者的故土。",
     "tags":["冰原","三部落","半神","兽灵"]},
    {"key":"shurima","name":"恕瑞玛","en":"Shurima","emblem":"☀","color":"#f39c12","match":"恕瑞玛",
     "desc":"大陆南部的浩瀚沙漠，曾经的飞升者帝国故土。太阳圆盘与暗裔的源头，皇帝阿兹尔复辟之地。",
     "tags":["沙漠","飞升者","太阳圆盘","暗裔源头"]},
    {"key":"shadowisles","name":"暗影岛","en":"Shadow Isles","emblem":"☠","color":"#34495e","match":"暗影岛",
     "desc":"西部海域的诅咒之地，原名福光岛。因佛耶戈的破败之咒化为黑雾弥漫的死亡之域。",
     "tags":["黑雾","破败","亡灵","诅咒"]},
    {"key":"targon","name":"巨神峰","en":"Mount Targon","emblem":"✧","color":"#9b59b6","match":"巨神峰",
     "desc":"大陆东南的巍峨神山，星灵与凡人的交汇之地。日（蕾欧娜）与月（黛安娜）之选的对立核心。",
     "tags":["星灵","日月","飞升","神话"]},
    {"key":"bilgewater","name":"比尔吉沃特","en":"Bilgewater","emblem":"⚓","color":"#1abc9c","match":"比尔吉沃特",
     "desc":"东部海湾的港口城市群，海盗、走私与深海恐怖的交汇点。娜伽卡波拉斯信仰的中心。",
     "tags":["港口","海盗","深海","贸易"]},
    {"key":"void","name":"虚空·伊卡希亚","en":"The Void","emblem":"◉","color":"#8e44ad","match":"虚空",
     "desc":"北方冰原深处的异界裂缝，吞噬一切的深渊。监视者与虚空军团的领地，曾毁灭恕瑞玛古城。",
     "tags":["监视者","吞噬","裂缝","异界"]},
    {"key":"ixtal","name":"以绪塔尔","en":"Ixtal","emblem":"🌿","color":"#27ae60","match":"以绪塔尔",
     "desc":"大陆东南的隐世丛林，元素魔法的古老城邦。以绪塔尔议会统治，长期与世隔绝。",
     "tags":["丛林","元素魔法","隐世","议会"]},
    {"key":"bandle","name":"班德尔城","en":"Bandle City","emblem":"✿","color":"#f1c40f","match":"班德尔城",
     "desc":"约德尔人的神秘家园，存在于精神领域与物质领域的交汇处，位置飘忽不定。",
     "tags":["约德尔人","精神领域","童话","魔法"]},
    {"key":"darkin","name":"暗裔·流亡地","en":"Darkin","emblem":"▲","color":"#8b0000","match":"暗裔",
     "desc":"横跨恕瑞玛与艾欧尼亚的古老灾祸。堕落的飞升者被封印于武器中，少数（如扎亨）保留理智。",
     "tags":["堕落飞升者","封印武器","腐化","跨地区"]},
    {"key":"runeterra","name":"符文之地·流浪者","en":"Runeterra Wanderers","emblem":"🌐","color":"#a09b8c","match":"符文之地",
     "desc":"不属于任何地区的流浪者与守护者：符文法师瑞兹、众星之子索拉卡、星界游神巴德等，守护着整个世界的平衡。",
     "tags":["流浪者","世界守护者","符文","无固定归属"]},
]

CAT_CN = {"ad":("攻击属性","#c0392b","⚔"), "ap":("法术属性","#9b59b6","✦"),
          "def":("防御属性","#27ae60","🛡"), "util":("功能属性","#f1c40f","👟"),
          "spec":("特殊机制","#00b4d8","✧")}

# ============ 1. 解析属性详解页 ============

def parse_stats():
    html = open(os.path.join(BASE, "lol_item_stats_guide.html"), encoding="utf-8").read()
    card_pat = re.compile(
        r'<div class="stat-card (ad|ap|def|util|spec)">\s*'
        r'<div class="stat-header">\s*'
        r'<div class="stat-icon [^"]*">([^<]*)</div>\s*'
        r'<div><div class="stat-name">([^<]+)</div><div class="stat-en">([^<]*)</div></div>\s*'
        r'</div>\s*'
        r'<div class="stat-body">(.*?)</div>\s*'
        r'<div class="stat-formula">(.*?)</div>\s*'
        r'(?:<div class="stat-tags">(.*?)</div>)?', re.S)
    stats = []
    for m in card_pat.finditer(html):
        cat, icon, name, en, body, formula, tags_html = m.groups()
        items = re.findall(r'<span class="stat-tag items">([^<]+)</span>', tags_html or "")
        stats.append({"cat": cat, "icon": icon.strip(), "name": name.strip(),
                      "en": en.strip(), "body": body.strip(),
                      "formula": formula.strip(), "items": items})
    return stats

# ============ 通用映射 ============

def build_item_name_map():
    """items/ 目录文件名 -> 装备名(去后缀) 映射; 名称 -> 文件名"""
    idir = os.path.join(BASE, "items")
    name2file = {}
    for f in os.listdir(idir):
        if not f.endswith(".html"):
            continue
        base = f[:-5]
        name = re.sub(r"_\d{4,}$", "", base)  # 去重名后缀
        if name not in name2file:  # 纯净名优先
            name2file[name] = f
    return name2file

def build_champ_map():
    """名称 -> (文件名, en, 称号, 角色)"""
    cmap = {}
    for f in os.listdir(os.path.join(BASE, "champions")):
        m = re.match(r"^(\d{3})_(.+)\.html$", f)
        if not m:
            continue
        name = m.group(2)
        info = next((c for c in CHAMPIONS if c["name"] == name), None)
        cmap[name] = {"file": f, "en": info["en"] if info else "",
                      "title": info.get("title", "") if info else "",
                      "role": info.get("role", "") if info else ""}
    return cmap

# ============ 页面模板 ============

COMMON_CSS = """
  :root{--gold:#c8aa6e;--gold-light:#f0e6d2;--bg:#0a1428;--card:#091428;--card-hover:#13202f;--text:#fef7e0;--dim:#a09b8c;--accent:#0ac8b9}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:"Microsoft YaHei",sans-serif;color:var(--text);background:linear-gradient(135deg,#0a1428 0%,#1a2332 50%,#0a1428 100%);background-attachment:fixed;min-height:100vh}
  a{text-decoration:none;color:inherit}
  .top-nav{position:sticky;top:0;z-index:100;background:rgba(10,20,40,0.95);backdrop-filter:blur(10px);padding:10px 20px;border-bottom:1px solid rgba(200,170,110,0.3);display:flex;gap:16px;align-items:center;flex-wrap:wrap}
  .top-nav a{color:var(--dim);font-size:0.85em;transition:color .2s}
  .top-nav a:hover{color:var(--gold)}
  .nav-arrows{margin-left:auto;display:flex;gap:12px}
  .nav-arrows a{color:var(--gold);font-size:0.85em}
  .wrap{max-width:1000px;margin:0 auto;padding:30px 20px}
  .hero{display:flex;gap:22px;align-items:flex-start;background:var(--card);border:1px solid rgba(200,170,110,0.25);border-radius:14px;padding:26px;margin-bottom:24px;box-shadow:0 10px 30px rgba(0,0,0,.35)}
  .hero-emblem{width:90px;height:90px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:2.6em;flex-shrink:0;color:#fff}
  .hero h1{font-size:1.9em;background:linear-gradient(180deg,var(--gold-light) 0%,var(--gold) 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;margin-bottom:4px}
  .hero .sub{color:var(--dim);font-size:0.92em;margin-bottom:10px}
  .badges{display:flex;gap:8px;flex-wrap:wrap}
  .badge{font-size:0.72em;padding:3px 10px;border-radius:8px;border:1px solid rgba(200,170,110,0.35);background:rgba(200,170,110,0.12);color:var(--gold-light)}
  .section{background:var(--card);border:1px solid rgba(200,170,110,0.2);border-radius:12px;padding:22px;margin-bottom:20px}
  .section h2{font-size:1.1em;color:var(--gold);border-left:3px solid var(--gold);padding-left:10px;margin-bottom:14px;letter-spacing:1px}
  .desc-line{line-height:1.9;font-size:0.95em}
  .desc-line b{color:var(--gold-light)}
  .formula{margin-top:12px;padding:12px 16px;background:rgba(0,90,130,0.15);border:1px solid rgba(0,90,130,0.25);border-radius:8px;font-size:0.88em;color:#5dade2;font-family:Consolas,monospace;line-height:1.8}
  .grid-tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:12px}
  .grid-tiles.champs{grid-template-columns:repeat(auto-fill,minmax(120px,1fr))}
  .tile{display:flex;flex-direction:column;align-items:center;gap:6px;background:var(--card);border:1px solid rgba(200,170,110,0.15);border-radius:10px;padding:14px 8px;transition:all .25s;text-align:center}
  a.tile:hover{background:var(--card-hover);border-color:var(--gold);transform:translateY(-3px)}
  .tile img{width:52px;height:52px;border-radius:50%;border:2px solid rgba(200,170,110,0.3);object-fit:cover;transition:border-color .25s}
  a.tile:hover img{border-color:var(--gold)}
  .tile .t-name{font-size:0.84em;color:var(--gold-light)}
  .tile .t-meta{font-size:0.66em;color:var(--dim)}
  .tile .t-sub{font-size:0.68em;color:#5dade2}
  .fallback{display:flex;width:52px;height:52px;border-radius:50%;border:2px solid rgba(200,170,110,0.3);background:#1e2328;color:var(--gold);align-items:center;justify-content:center;font-size:1.2em}
  footer{text-align:center;padding:24px;color:var(--dim);font-size:0.78em;border-top:1px solid rgba(200,170,110,0.2)}
  .no-data{color:var(--dim);font-style:italic;font-size:0.85em;opacity:0.7}
"""

def top_nav(back, prev_link, next_link):
    return ('<nav class="top-nav"><a href="../index.html">🏠 首页</a>{}'
            '<div class="nav-arrows">{}{}</div></nav>').format(back, prev_link, next_link)

# ============ 2. 生成属性详情页 ============

def gen_stat_pages(stats, item_name2file):
    sdir = os.path.join(BASE, "stats")
    os.makedirs(sdir, exist_ok=True)

    def fname(s):
        n = s["name"].replace("（Lethality）", "").replace("/", "").strip()
        return n + ".html"

    files = [fname(s) for s in stats]
    n_ok = 0
    for idx, s in enumerate(stats):
        cat_cn, cat_color, cat_icon = CAT_CN[s["cat"]]
        prev_l = ('<a href="{}">← {}</a>'.format(files[idx-1], stats[idx-1]["name"])) if idx > 0 else ""
        next_l = ('<a href="{}">{} →</a>'.format(files[idx+1], stats[idx+1]["name"])) if idx < len(stats)-1 else ""

        # 代表装备卡片(链接到 items/)
        tiles = []
        for iname in s["items"]:
            f = item_name2file.get(iname)
            iid_m = None
            # 从item文件名找ID: 读item_pages.json反查或从 items/*.html 提取太慢, 用 name->id via json
            iid = ITEM_NAME2ID.get(iname)
            icon = ("../assets/item/{}.png".format(iid)) if iid else None
            if f and icon:
                tiles.append('<a class="tile" href="../items/{}"><img src="{}" onerror="this.outerHTML=\'<div class=\\\'fallback\\\'>⚔</div>\'"><span class="t-name">{}</span></a>'.format(f, icon, iname))
            else:
                tiles.append('<div class="tile"><div class="fallback">⚔</div><span class="t-name">{}</span></div>'.format(iname))

        formula_html = ('<div class="section"><h2>计算公式</h2><div class="formula">{}</div></div>'.format(
            s["formula"].replace("<br>", "<br>"))) if s["formula"] else ""

        html = """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} | 英雄联盟属性机制详解</title>
<style>{css}</style></head>
<body>
{nav}
<div class="wrap">
  <div class="hero">
    <div class="hero-emblem" style="background:{color}">{icon}</div>
    <div>
      <h1>{name}</h1>
      <p class="sub">{en}</p>
      <div class="badges">
        <span class="badge" style="border-color:{color};color:{color}">{cat_icon} {cat}</span>
        <span class="badge">英雄联盟属性机制</span>
      </div>
    </div>
  </div>
  <div class="section">
    <h2>机制说明</h2>
    <div class="desc-line">{body}</div>
  </div>
  {formula_html}
  <div class="section">
    <h2>代表装备</h2>
    <div class="grid-tiles">{tiles}</div>
  </div>
</div>
<footer>英雄联盟资料库 · 属性机制详解 · 点击装备卡片可查看装备详情</footer>
</body></html>""".format(
            css=COMMON_CSS, nav=top_nav('<a href="../lol_item_stats_guide.html">📜 属性总览</a>', prev_l, next_l),
            name=s["name"], en=s["en"], icon=s["icon"], color=cat_color,
            cat_icon=cat_icon, cat=cat_cn, body=s["body"],
            formula_html=formula_html, tiles="".join(tiles))
        with open(os.path.join(sdir, files[idx]), "w", encoding="utf-8") as f:
            f.write(html)
        n_ok += 1
    return files, n_ok

# ============ 3. 生成地区详情页 ============

def gen_region_pages(cmap):
    rdir = os.path.join(BASE, "regions")
    os.makedirs(rdir, exist_ok=True)

    files = [r["name"] + ".html" for r in REGIONS]
    total = 0
    for idx, r in enumerate(REGIONS):
        prev_l = ('<a href="{}">← {}</a>'.format(files[idx-1], REGIONS[idx-1]["name"])) if idx > 0 else ""
        next_l = ('<a href="{}">{} →</a>'.format(files[idx+1], REGIONS[idx+1]["name"])) if idx < len(REGIONS)-1 else ""

        champs = [c for c in CHAMPIONS if c.get("region") == r["match"]]
        champs.sort(key=lambda c: c["name"])
        tiles = []
        for c in champs:
            cm = cmap.get(c["name"])
            if not cm:
                continue
            tiles.append('<a class="tile" href="../champions/{f}" title="{t}"><img src="../assets/champion/{en}.png" onerror="this.outerHTML=\'<div class=\\\'fallback\\\'>{n0}</div>\'"><span class="t-name">{n}</span><span class="t-meta">{t}</span></a>'.format(
                f=cm["file"], t=c.get("title", ""), en=c["en"], n0=c["name"][0], n=c["name"]))
        total += len(tiles)

        tags_html = "".join('<span class="badge">{}</span>'.format(t) for t in r["tags"])

        html = """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} | 英雄联盟地区阵营</title>
<style>{css}</style></head>
<body>
{nav}
<div class="wrap">
  <div class="hero">
    <div class="hero-emblem" style="background:{color}">{emblem}</div>
    <div>
      <h1>{name}</h1>
      <p class="sub">{en}</p>
      <div class="badges">{tags}<span class="badge">{count} 位英雄</span></div>
    </div>
  </div>
  <div class="section">
    <h2>地区简介</h2>
    <div class="desc-line">{desc}</div>
  </div>
  <div class="section">
    <h2>地区英雄（{count}）</h2>
    <div class="grid-tiles champs">{tiles}</div>
  </div>
</div>
<footer>英雄联盟资料库 · 地区阵营图鉴 · 点击英雄头像查看英雄详情</footer>
</body></html>""".format(
            css=COMMON_CSS, nav=top_nav('<a href="../lol_runeterra_map.html">🗺 符文之地地图</a>', prev_l, next_l),
            name=r["name"], en=r["en"], emblem=r["emblem"], color=r["color"],
            tags=tags_html, count=len(tiles), desc=r["desc"], tiles="".join(tiles))
        with open(os.path.join(rdir, files[idx]), "w", encoding="utf-8") as f:
            f.write(html)
    return files, total

# ============ 4. 更新 index.html ============

def update_index(stat_files, region_files, stats):
    path = os.path.join(BASE, "index.html")
    html = open(path, encoding="utf-8").read()

    # 4.1 统计数字更新: 158英雄 / 864装备详情 / 25属性 / 15地区
    html = html.replace('<div class="stat"><b>616</b><span>装备数据</span></div>',
                        '<div class="stat"><b>864</b><span>装备详情</span></div>')
    html = html.replace('<div class="stat"><b>13</b><span>地区阵营</span></div>',
                        '<div class="stat"><b>15</b><span>地区阵营</span></div>')

    # 4.2 01 世界观探索: 增加地区阵营网格
    region_tiles = []
    for idx, r in enumerate(REGIONS):
        region_tiles.append('<a class="champ-tile" href="regions/{f}" title="{en}" style="padding:16px 6px 12px"><span style="width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;background:{c};font-size:1.4em;margin-bottom:8px;color:#fff">{e}</span><span class="tile-name">{n}</span><span class="tile-meta">{cnt}位英雄</span></a>'.format(
            f=region_files[idx], en=r["en"], c=r["color"], e=r["emblem"], n=r["name"],
            cnt=sum(1 for c in CHAMPIONS if c.get("region") == r["match"])))
    region_block = ('  <h2 class="sec"><span class="no">02</span>地区阵营（15个）</h2>\n'
                    '  <p class="sec-desc">符文之地的势力版图，每个地区独立成页：地区背景 + 该地区全部英雄（头像可点击进入英雄详情）。</p>\n'
                    '  <div class="champ-grid" style="grid-template-columns:repeat(auto-fill,minmax(128px,1fr))">' +
                    "".join(region_tiles) + '</div>\n\n')
    html = html.replace('  <h2 class="sec"><span class="no">02</span>装备系统</h2>', region_block + '  <h2 class="sec"><span class="no">03</span>装备系统</h2>')

    # 4.3 装备系统区块: 增加属性图鉴网格
    stat_tiles = []
    for idx, s in enumerate(stats):
        cat_cn, cat_color, _ = CAT_CN[s["cat"]]
        stat_tiles.append('<a class="champ-tile" href="stats/{f}" title="{en}" style="padding:14px 6px 12px"><span style="font-size:1.6em;margin-bottom:6px">{i}</span><span class="tile-name">{n}</span><span class="tile-meta" style="color:{c}">{cat}</span></a>'.format(
            f=stat_files[idx], en=s["en"], i=s["icon"], n=s["name"], c=cat_color, cat=cat_cn))
    stat_block = ('  <h2 class="sec" style="margin-top:40px"><span class="no">04</span>属性图鉴（25项）</h2>\n'
                  '  <p class="sec-desc">每项属性独立成页：机制说明 + 计算公式 + 代表装备（可点击进入装备详情）。</p>\n'
                  '  <div class="champ-grid">' + "".join(stat_tiles) + '</div>\n\n')
    html = html.replace('  <h2 class="sec"><span class="no">03</span>英雄图鉴（158位）</h2>', stat_block + '  <h2 class="sec"><span class="no">05</span>英雄图鉴（158位）</h2>')

    # 4.4 后续编号顺延
    html = html.replace('  <h2 class="sec"><span class="no">04</span>项目工具脚本</h2>',
                        '  <h2 class="sec"><span class="no">06</span>项目工具脚本</h2>')

    # 4.5 工具表补充
    html = html.replace(
        '<tr><td>add_champion_images.py</td>',
        '<tr><td>generate_item_pages.py</td><td>生成864个装备详情页（含变身/已移除装备）</td><td>items/*.html + item_pages.json</td></tr>\n'
        '<tr><td>localize_assets.py</td><td>下载全部外部图片到本地并改写引用</td><td>assets/（离线可用）</td></tr>\n'
        '<tr><td>link_champion_items.py</td><td>英雄页装备卡片跳转到装备详情页</td><td>更新 champions/*.html</td></tr>\n'
        '<tr><td>add_rel_links.py</td><td>英雄页人物关系头像与跳转</td><td>更新 champions/*.html</td></tr>\n'
        '<tr><td>generate_stats_regions.py</td><td>生成25个属性页+15个地区页并更新首页</td><td>stats/ + regions/ + index.html</td></tr>\n'
        '    <tr><td>add_champion_images.py</td>')

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

# ============ 主流程 ============

if __name__ == "__main__":
    # 名称->ID 映射(用于属性页装备图标)
    ITEM_NAME2ID = {}
    pages = json.load(open(os.path.join(BASE, "item_pages.json"), encoding="utf-8"))
    # 从 items/ 详情页提取 id(文件内有 ../assets/item/{id}.png 的hero图)
    for iid, fn in pages.items():
        p = os.path.join(BASE, "items", fn)
        h = open(p, encoding="utf-8").read()
        m = re.search(r'<title>([^|]+?)\s*\|', h)
        if m:
            name = m.group(1).strip()
            if name not in ITEM_NAME2ID:
                ITEM_NAME2ID[name] = iid

    stats = parse_stats()
    print("解析属性数:", len(stats))

    item_name2file = build_item_name_map()
    cmap = build_champ_map()

    stat_files, n1 = gen_stat_pages(stats, item_name2file)
    print("属性详情页:", n1, "-> stats/")

    region_files, n2 = gen_region_pages(cmap)
    print("地区详情页:", len(region_files), "| 英雄瓦片总数:", n2, "-> regions/")

    update_index(stat_files, region_files, stats)
    print("index.html 已更新")
