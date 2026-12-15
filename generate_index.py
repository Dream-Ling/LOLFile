# -*- coding: utf-8 -*-
"""
生成项目引导首页 index.html
逻辑结构：世界观探索 → 英雄图鉴(按年代) → 装备系统 → 工具脚本
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champion_data import CHAMPIONS

BASE = os.path.dirname(os.path.abspath(__file__))
CHAMP_DIR = os.path.join(BASE, "champions")

# 英雄数据: name -> info
info = {}
for c in CHAMPIONS:
    info.setdefault(c["name"], c)

# 读取 champions 目录，解析 (序号, 名称, 文件名)
entries = []
for f in os.listdir(CHAMP_DIR):
    if not f.endswith(".html"):
        continue
    m = re.match(r"^(\d{3})_(.+)\.html$", f)
    if m:
        entries.append((int(m.group(1)), m.group(2), f))
entries.sort()

# 按年代分组
def decade(year):
    y = int(year)
    if y <= 2010:
        return "元老时代 2009-2010"
    if y <= 2015:
        return "扩张时代 2011-2015"
    if y <= 2020:
        return "神话时代 2016-2020"
    return "新时代 2021-2026"

DEC_ORDER = ["元老时代 2009-2010", "扩张时代 2011-2015", "神话时代 2016-2020", "新时代 2021-2026"]
groups = {d: [] for d in DEC_ORDER}
for num, name, fname in entries:
    c = info.get(name, {})
    year = re.sub(r"\D", "", str(c.get("release", ""))) or "2009"
    d = decade(year)
    groups[d].append({
        "num": num, "name": name, "file": fname,
        "en": c.get("en", ""), "title": c.get("title", ""),
        "region": c.get("region", "未知"), "role": c.get("role", ""),
        "year": year,
    })

# 英雄卡片HTML
def champ_card(c):
    return (
        '<a class="champ-tile" href="champions/{file}" title="{title}·{region}">'
        '<img src="https://ddragon.leagueoflegends.com/cdn/16.17.1/img/champion/{en}.png" '
        'onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\'" alt="">'
        '<span class="tile-fallback">{name[0]}</span>'
        '<span class="tile-num">{num:03d}</span>'
        '<span class="tile-name">{name}</span>'
        '<span class="tile-meta">{region}·{role}</span>'
        '</a>'
    ).format(file=c["file"], title=c["title"], region=c["region"], en=c["en"],
             name=c["name"], num=c["num"], role=c["role"])

group_html = ""
for d in DEC_ORDER:
    champs = groups[d]
    if not champs:
        continue
    years = sorted(set(c["year"] for c in champs))
    group_html += (
        '<div class="era-section">'
        '<h3 class="era-title">{d}<span class="era-count">{n} 位英雄 · {y}</span></h3>'
        '<div class="champ-grid">{cards}</div>'
        '</div>'
    ).format(d=d, n=len(champs), y="、".join(years),
             cards="".join(champ_card(c) for c in champs))

TOTAL = len(entries)
HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>英雄联盟资料库 · 引导首页</title>
<style>
  :root{{
    --gold:#c8aa6e; --gold-light:#f0e6d2; --gold-dim:#785a28;
    --bg:#0a1428; --card:#091428; --card-hover:#13202f;
    --text:#fef7e0; --dim:#a09b8c;
    --blue:#0ac8b9; --red:#e74c3c;
  }}
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{font-family:"Microsoft YaHei",sans-serif;background:linear-gradient(160deg,#0a1428 0%,#12203a 45%,#0a1428 100%);background-attachment:fixed;color:var(--text);min-height:100vh}}
  .hero{{text-align:center;padding:60px 20px 40px;background:radial-gradient(ellipse at 50% 0%,rgba(0,90,130,0.35),transparent 65%)}}
  .hero h1{{font-size:2.6em;letter-spacing:6px;background:linear-gradient(180deg,var(--gold-light),var(--gold));-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;margin-bottom:10px}}
  .hero p{{color:var(--dim);letter-spacing:2px}}
  .stats{{display:flex;justify-content:center;gap:40px;margin-top:25px;flex-wrap:wrap}}
  .stat b{{display:block;font-size:2em;color:var(--gold-light)}}
  .stat span{{color:var(--dim);font-size:0.82em}}
  .wrap{{max-width:1280px;margin:0 auto;padding:10px 20px 70px}}
  h2.sec{{display:flex;align-items:center;gap:10px;font-size:1.5em;margin:55px 0 8px;color:var(--gold-light);border-bottom:2px solid var(--gold-dim);padding-bottom:10px}}
  h2.sec .no{{font-size:0.7em;color:var(--gold);border:1px solid var(--gold-dim);border-radius:50%;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center}}
  .sec-desc{{color:var(--dim);font-size:0.85em;margin-bottom:20px}}
  .nav-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}}
  .nav-card{{position:relative;display:block;background:var(--card);border:1px solid rgba(200,170,110,0.18);border-radius:12px;padding:24px 20px 20px;text-decoration:none;color:var(--text);transition:all .3s;overflow:hidden}}
  .nav-card::before{{content:'';position:absolute;inset:0 auto 0 0;width:4px;background:var(--gold);opacity:0;transition:opacity .3s}}
  .nav-card:hover{{background:var(--card-hover);border-color:var(--gold);transform:translateY(-4px);box-shadow:0 12px 30px rgba(0,0,0,.45)}}
  .nav-card:hover::before{{opacity:1}}
  .nav-card .ico{{font-size:1.9em;margin-bottom:10px;display:block}}
  .nav-card h3{{color:var(--gold-light);font-size:1.08em;margin-bottom:6px}}
  .nav-card p{{color:var(--dim);font-size:0.8em;line-height:1.65}}
  .nav-card .go{{position:absolute;top:18px;right:18px;color:var(--gold);opacity:0;transition:opacity .3s;font-size:1.1em}}
  .nav-card:hover .go{{opacity:1}}
  .era-section{{margin-bottom:34px}}
  .era-title{{font-size:1.12em;color:var(--gold);margin-bottom:14px;display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}}
  .era-count{{font-size:0.72em;color:var(--dim);font-weight:normal}}
  .champ-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:10px}}
  .champ-tile{{position:relative;display:flex;flex-direction:column;align-items:center;background:var(--card);border:1px solid rgba(200,170,110,0.14);border-radius:10px;padding:14px 6px 10px;text-decoration:none;color:var(--text);transition:all .25s}}
  .champ-tile img{{width:52px;height:52px;border-radius:50%;border:2px solid rgba(200,170,110,0.25);object-fit:cover;margin-bottom:8px;transition:border-color .25s}}
  .tile-fallback{{display:none;width:52px;height:52px;border-radius:50%;border:2px solid rgba(200,170,110,0.25);background:#1e2328;color:var(--gold);align-items:center;justify-content:center;font-size:1.25em;margin-bottom:8px}}
  .tile-num{{position:absolute;top:6px;left:8px;font-size:0.62em;color:var(--dim)}}
  .tile-name{{font-size:0.86em;color:var(--gold-light);margin-bottom:3px}}
  .tile-meta{{font-size:0.62em;color:var(--dim)}}
  .champ-tile:hover{{background:var(--card-hover);border-color:var(--gold);transform:translateY(-3px)}}
  .champ-tile:hover img{{border-color:var(--gold)}}
  .filter-bar{{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 24px}}
  .filter-btn{{padding:5px 14px;font-size:0.78em;border:1px solid rgba(200,170,110,0.25);background:var(--card);color:var(--dim);border-radius:16px;cursor:pointer;transition:all .25s}}
  .filter-btn:hover{{color:var(--gold-light);border-color:var(--gold)}}
  .filter-btn.on{{background:rgba(200,170,110,0.18);color:var(--gold-light);border-color:var(--gold)}}
  table.tools{{width:100%;border-collapse:collapse;font-size:0.84em}}
  table.tools th{{text-align:left;color:var(--gold);padding:10px 12px;border-bottom:1px solid var(--gold-dim)}}
  table.tools td{{padding:10px 12px;border-bottom:1px solid rgba(200,170,110,0.1);color:var(--text)}}
  table.tools td:first-child{{color:var(--gold-light);font-family:Consolas,monospace}}
  table.tools td:nth-child(2){{color:var(--dim)}}
  footer{{text-align:center;padding:30px;border-top:1px solid rgba(200,170,110,0.2);color:var(--dim);font-size:0.78em;line-height:1.8}}
  .back-top{{position:fixed;right:22px;bottom:26px;width:44px;height:44px;border-radius:50%;background:rgba(200,170,110,0.15);border:1px solid var(--gold-dim);color:var(--gold);font-size:1.2em;cursor:pointer;display:none;align-items:center;justify-content:center;text-decoration:none;transition:all .25s;z-index:50}}
  .back-top:hover{{background:rgba(200,170,110,0.3)}}
  @media(max-width:768px){{.hero h1{{font-size:1.7em}}.champ-grid{{grid-template-columns:repeat(auto-fill,minmax(104px,1fr))}}}}
</style>
</head>
<body>

<div class="hero">
  <h1>英雄联盟资料库</h1>
  <p>RUNETERRA ARCHIVE · 英雄 · 世界观 · 装备 一站式导航</p>
  <div class="stats">
    <div class="stat"><b>{TOTAL}</b><span>英雄图鉴</span></div>
    <div class="stat"><b>616</b><span>装备数据</span></div>
    <div class="stat"><b>25</b><span>属性机制</span></div>
    <div class="stat"><b>13</b><span>地区阵营</span></div>
  </div>
</div>

<div class="wrap">

  <h2 class="sec"><span class="no">01</span>世界观探索</h2>
  <p class="sec-desc">先了解符文之地的版图与英雄羁绊，再看个体英雄的故事，阅读顺序由面到点。</p>
  <div class="nav-grid">
    <a class="nav-card" href="lol_runeterra_map.html">
      <span class="go">→</span><span class="ico">🗺</span>
      <h3>符文之地地图</h3>
      <p>13大阵营方位总览：德玛西亚、诺克萨斯、艾欧尼亚……点击标记查看各地区简介与代表英雄。建议作为阅读起点。</p>
    </a>
    <a class="nav-card" href="lol_champions_relationships.html">
      <span class="go">→</span><span class="ico">🕸</span>
      <h3>英雄关系总览</h3>
      <p>按地区分组的163位英雄关系网：亲族、恋人、盟友、宿敌、仇敌、师徒七类羁绊，含2024-2026最新剧情。</p>
    </a>
  </div>

  <h2 class="sec"><span class="no">02</span>装备系统</h2>
  <p class="sec-desc">先弄懂属性机制，再去装备库检索具体装备，配合英雄页面的出装推荐使用。</p>
  <div class="nav-grid">
    <a class="nav-card" href="lol_item_stats_guide.html">
      <span class="go">→</span><span class="ico">📖</span>
      <h3>属性机制详解</h3>
      <p>攻击/法术/防御/功能/特殊机制五大类25项属性的公式与规则：穿甲计算、护甲减伤、技能急速、重伤机制等。</p>
    </a>
    <a class="nav-card" href="lol_items.html">
      <span class="go">→</span><span class="ico">⚔</span>
      <h3>全装备库（616件）</h3>
      <p>Data Dragon官方数据：属性、价格、冷却、上线赛季、国服启用/停用标记，支持分类筛选与搜索。</p>
    </a>
  </div>

  <h2 class="sec"><span class="no">03</span>英雄图鉴（{TOTAL}位）</h2>
  <p class="sec-desc">按上线年代分组，序号即上线顺序。每位英雄含官方原画、背景故事、技能详情与五套分阵容出装。</p>
  <div class="filter-bar" id="filterBar">
    <button class="filter-btn on" data-era="all" onclick="filterEra(this)">全部 {TOTAL}</button>
    <button class="filter-btn" data-era="元老时代 2009-2010" onclick="filterEra(this)">元老时代 {n0}</button>
    <button class="filter-btn" data-era="扩张时代 2011-2015" onclick="filterEra(this)">扩张时代 {n1}</button>
    <button class="filter-btn" data-era="神话时代 2016-2020" onclick="filterEra(this)">神话时代 {n2}</button>
    <button class="filter-btn" data-era="新时代 2021-2026" onclick="filterEra(this)">新时代 {n3}</button>
  </div>
  {group_html}

  <h2 class="sec"><span class="no">04</span>项目工具脚本</h2>
  <p class="sec-desc">本资料库由以下Python脚本驱动生成，修改数据后可重新运行更新页面。</p>
  <table class="tools">
    <tr><th>脚本</th><th>用途</th><th>产出</th></tr>
    <tr><td>champion_data.py</td><td>英雄数据库（故事/关系/地区/上线时间）</td><td>数据源，被所有脚本引用</td></tr>
    <tr><td>fetch_champion_skills.py</td><td>从Riot API拉取官方技能数据</td><td>champion_skills.json</td></tr>
    <tr><td>generate_champion_pages.py</td><td>生成158个英雄详情页（故事+技能+出装）</td><td>champions/*.html</td></tr>
    <tr><td>generate_items_page.py</td><td>生成616件装备库页面</td><td>lol_items.html</td></tr>
    <tr><td>add_champion_images.py</td><td>为关系总览页注入英雄头像</td><td>更新 lol_champions_relationships.html</td></tr>
    <tr><td>rename_champion_files.py</td><td>按上线时间重命名英雄页并编号</td><td>champions/NNN_名称.html</td></tr>
  </table>

</div>

<a class="back-top" id="backTop" href="#" onclick="window.scrollTo({{top:0,behavior:'smooth'}});return false">↑</a>

<footer>
  <p>英雄联盟资料库 · 数据来源 Riot Data Dragon 16.17.1 · 剧情设定截止2026年6月（第173位英雄洛克）</p>
  <p>© Riot Games · 仅供学习参考</p>
</footer>

<script>
function filterEra(btn){{
  document.querySelectorAll('.filter-btn').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on');
  const era=btn.dataset.era;
  document.querySelectorAll('.era-section').forEach(s=>{{
    s.style.display=(era==='all'||s.dataset.era===era)?'':'none';
  }});
}}
// 标记era供筛选
document.querySelectorAll('.era-section').forEach(s=>{{
  s.dataset.era=s.querySelector('.era-title').childNodes[0].textContent.trim();
}});
// 返回顶部按钮
const bt=document.getElementById('backTop');
window.addEventListener('scroll',()=>{{bt.style.display=window.scrollY>600?'flex':'none'}});
</script>
</body>
</html>
"""

n0 = len(groups["元老时代 2009-2010"])
n1 = len(groups["扩张时代 2011-2015"])
n2 = len(groups["神话时代 2016-2020"])
n3 = len(groups["新时代 2021-2026"])

html = HTML.format(TOTAL=TOTAL, group_html=group_html, n0=n0, n1=n1, n2=n2, n3=n3)

out = os.path.join(BASE, "index.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("已生成:", out)
print("英雄总数:", TOTAL, "| 元老{} 扩张{} 神话{} 新时代{}".format(n0, n1, n2, n3))
