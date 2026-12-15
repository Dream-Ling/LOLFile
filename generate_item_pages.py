# -*- coding: utf-8 -*-
"""
为 lol_items.html 中所有装备生成独立详情页 items/{名称}.html
内容: 属性面板 / 完整效果(净化Data Dragon描述HTML) / 合成路线(from→本件→to)
      / 适配分析(推荐英雄链接到champions页面) / 上下件导航
图标使用本地 assets/item/ 缺失自动下载
输出 item_pages.json 供总览页生成跳转链接
"""
import json
import os
import re
import ssl
import sys
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
ITEMS_DIR = os.path.join(BASE, "items")
ASSET_ITEM = os.path.join(BASE, "assets", "item")
VERSION = "16.17.1"
ITEM_URL = "https://ddragon.leagueoflegends.com/cdn/{}/data/zh_CN/item.json".format(VERSION)
ICON_URL = "https://ddragon.leagueoflegends.com/cdn/{}/img/item/{{}}.png".format(VERSION)

sys.path.insert(0, BASE)
from generate_items_page import (RELEASE_DATES, ITEM_GUIDE, clean_html,
                                 parse_cooldown, get_category_sort_key)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

TAG_CN = {
    "Damage": "攻击", "Defense": "防御", "Magic": "法术", "Movement": "移速",
    "Support": "辅助", "Mana": "法力", "Consumable": "消耗品", "Stealth": "潜行",
    "Lane": "对线", "Jungle": "打野", "CriticalStrike": "暴击", "AttackSpeed": "攻速",
    "SpellDamage": "法术强度", "Health": "生命值", "HealthRegen": "生命回复",
    "Armor": "护甲", "SpellBlock": "魔抗", "CooldownReduction": "冷却缩减",
    "NonbootsMovementSpeed": "移速", "LifeSteal": "生命偷取",
    "ArmorPenetration": "护甲穿透", "MagicPenetration": "法术穿透",
    "GoldPer": "金币", "Boots": "鞋子", "Trinket": "饰品",
}

STAT_MAP = {
    "FlatPhysicalDamageMod": "攻击力", "FlatMagicDamageMod": "法术强度",
    "FlatArmorMod": "护甲", "FlatSpellBlockMod": "魔法抗性",
    "FlatHPPoolMod": "生命值", "FlatMPPoolMod": "法力值",
    "FlatMovementSpeedMod": "移动速度", "FlatAttackSpeedMod": "攻击速度",
    "FlatCritChanceMod": "暴击率", "FlatLifeStealMod": "生命偷取",
    "PercentLifeStealMod": "生命偷取", "FlatHPRegenMod": "生命回复",
    "FlatMPRegenMod": "法力回复", "FlatCooldownReductionMod": "技能急速",
    "PercentAttackSpeedMod": "攻击速度", "PercentHPPoolMod": "生命值",
    "PercentMovementSpeedMod": "移动速度", "PercentLifeStealMod": "生命偷取",
    "FlatArmorPenetrationMod": "护甲穿透", "FlatMagicPenetrationMod": "法术穿透",
    "PercentArmorPenetrationMod": "护甲穿透", "PercentMagicPenetrationMod": "法术穿透",
}

CHAMPION_ALIAS = {"维克斯": "薇古丝", "韦鲁斯": "维鲁斯"}


def sanitize_filename(name):
    for ch in '\\/:*?"<>|':
        name = name.replace(ch, "－" if ch == "/" else "")
    return name.strip()


def sanitize_desc(desc):
    """净化 Data Dragon 描述HTML为受控样式"""
    m = re.search(r"<mainText>(.*?)</mainText>", desc, re.S)
    if m:
        desc = m.group(1)
    desc = re.sub(r"<stats>.*?</stats>", "", desc, flags=re.S)
    desc = desc.replace("<ornnBonus>", '<div class="fx-ornn">⚙ 奥恩升级加成').replace("</ornnBonus>", "</div>")
    desc = re.sub(r"<passive>(.*?)</passive>", r'<span class="fx-name">\1</span>', desc, flags=re.S)
    desc = re.sub(r"<active>(.*?)</active>", r'<span class="fx-name fx-active">\1</span>', desc, flags=re.S)
    desc = re.sub(r"<attention>(.*?)</attention>", r'<b class="fx-att">\1</b>', desc, flags=re.S)
    for kw in ("keywordLegend", "keywordStealth", "keywordChampName"):
        desc = re.sub(r"<%s>(.*?)</%s>" % (kw, kw), r'<span class="fx-kw">\1</span>', desc, flags=re.S)
    for kw in ("rarityMythic", "rarityLegendary"):
        desc = re.sub(r"<%s>(.*?)</%s>" % (kw, kw), r'<span class="fx-rarity">\1</span>', desc, flags=re.S)
    desc = re.sub(r"<status>(.*?)</status>", r'<span class="fx-status">\1</span>', desc)
    desc = re.sub(r"</?font[^>]*>", "", desc)
    desc = re.sub(r"<br\s*/?>\s*<br\s*/?>", "</p><p>", desc)
    desc = re.sub(r"<br\s*/?>", "<br>", desc)
    desc = re.sub(r"</?(?!(?:b|span|div|p|br|hr)\b)[a-zA-Z][^>]*>", "", desc)
    return desc.strip()


def build_stats_lines(stats):
    lines = []
    for k, v in stats.items():
        if v == 0:
            continue
        dn = STAT_MAP.get(k, k)
        if "Percent" in k:
            lines.append("{}: {:+.0f}%".format(dn, v * 100))
        else:
            lines.append("{}: {:+.0f}".format(dn, v))
    return lines


def fetch_icon(iid):
    """下载缺失图标"""
    path = os.path.join(ASSET_ITEM, iid + ".png")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    try:
        req = urllib.request.Request(ICON_URL.format(iid), headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, context=ctx, timeout=20).read()
        with open(path, "wb") as f:
            f.write(data)
    except Exception as e:
        print("  图标下载失败:", iid, e)


def node_html(iid, raw, pages):
    """合成路线节点"""
    info = raw.get(iid)
    if not info:
        return ""
    name = info.get("name", "")
    gold = info.get("gold", {}).get("total", 0)
    fetch_icon(iid)
    icon = "../assets/item/{}.png".format(iid)
    if iid in pages:
        return ('<a class="build-node" href="{}" title="{}"><img src="{}" alt="{}">'
                '<span class="bn-name">{}</span><span class="bn-gold">💰{}</span></a>').format(
                    pages[iid], name, icon, name, name, gold)
    return ('<div class="build-node"><img src="{}" alt="{}">'
            '<span class="bn-name">{}</span><span class="bn-gold">💰{}</span></div>').format(
                icon, name, name, gold)


def champ_link_html(text, champ_map):
    """推荐英雄文本 → 链接"""
    parts = re.split(r"[、,，]", text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        real = CHAMPION_ALIAS.get(p, p)
        if real in champ_map:
            out.append('<a class="champ-link" href="../champions/{}">{}</a>'.format(champ_map[real], p))
        else:
            out.append('<span class="champ-plain">{}</span>'.format(p))
    return " ".join(out)


PAGE_TMPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} | 英雄联盟装备详解</title>
<style>
  :root {{ --gold:#c8aa6e; --gold-light:#f0e6d2; --bg:#0a1428; --card:#091428;
    --card-hover:#1e2328; --text:#fef7e0; --dim:#a09b8c; --accent:#0ac8b9; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:"Microsoft YaHei","PingFang SC",sans-serif; color:var(--text);
    background:linear-gradient(135deg,#0a1428 0%,#1a2332 50%,#0a1428 100%); background-attachment:fixed; min-height:100vh; }}
  a {{ text-decoration:none; color:inherit; }}
  .top-nav {{ position:sticky; top:0; z-index:100; background:rgba(10,20,40,0.95);
    backdrop-filter:blur(10px); padding:10px 20px; border-bottom:1px solid rgba(200,170,110,0.3);
    display:flex; gap:16px; align-items:center; flex-wrap:wrap; }}
  .top-nav a {{ color:var(--dim); font-size:0.85em; transition:color 0.2s; }}
  .top-nav a:hover {{ color:var(--gold); }}
  .nav-arrows {{ margin-left:auto; display:flex; gap:12px; }}
  .nav-arrows a {{ color:var(--gold); font-size:0.85em; }}
  .wrap {{ max-width:1000px; margin:0 auto; padding:30px 20px; }}
  .hero {{ display:flex; gap:22px; align-items:flex-start; background:var(--card);
    border:1px solid rgba(200,170,110,0.25); border-radius:14px; padding:26px; margin-bottom:24px;
    box-shadow:0 10px 30px rgba(0,0,0,0.35); }}
  .hero-img {{ width:96px; height:96px; border-radius:12px; border:2px solid var(--gold);
    background:#1e2328; flex-shrink:0; object-fit:cover; }}
  .hero h1 {{ font-size:2em; background:linear-gradient(180deg,var(--gold-light) 0%,var(--gold) 100%);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; margin-bottom:4px; }}
  .plaintext {{ color:var(--dim); font-style:italic; margin-bottom:10px; }}
  .badges {{ display:flex; gap:8px; flex-wrap:wrap; margin-bottom:10px; }}
  .badge {{ font-size:0.72em; padding:3px 10px; border-radius:8px; border:1px solid; }}
  .b-cat {{ background:rgba(0,90,130,0.2); color:#5dade2; border-color:rgba(0,90,130,0.4); }}
  .b-release {{ background:rgba(155,89,182,0.15); color:#bb8fce; border-color:rgba(155,89,182,0.35); }}
  .b-cd {{ background:rgba(10,200,185,0.12); color:var(--accent); border-color:rgba(10,200,185,0.35); }}
  .b-on {{ background:rgba(39,174,96,0.15); color:#58d68d; border-color:rgba(39,174,96,0.4); }}
  .b-off {{ background:rgba(192,57,43,0.15); color:#e74c3c; border-color:rgba(192,57,43,0.45); }}
  .gold-line {{ color:#f1c40f; font-size:0.95em; }}
  .gold-line span {{ margin-right:16px; }}
  .section {{ background:var(--card); border:1px solid rgba(200,170,110,0.2); border-radius:12px;
    padding:22px; margin-bottom:20px; }}
  .section h2 {{ font-size:1.1em; color:var(--gold); border-left:3px solid var(--gold);
    padding-left:10px; margin-bottom:14px; letter-spacing:1px; }}
  .stats-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:8px; }}
  .stat-cell {{ background:rgba(10,200,185,0.08); border:1px solid rgba(10,200,185,0.2);
    border-radius:8px; padding:8px 12px; font-size:0.88em; color:var(--accent); }}
  .fx {{ line-height:1.9; font-size:0.92em; color:var(--text); }}
  .fx p {{ margin-bottom:10px; }}
  .fx-name {{ display:inline-block; color:var(--gold); font-weight:bold; margin-right:6px; }}
  .fx-active {{ color:#5dade2; }}
  .fx-att {{ color:var(--accent); font-size:1.05em; }}
  .fx-kw {{ color:#5dade2; }}
  .fx-rarity {{ color:#bb8fce; font-weight:bold; }}
  .fx-status {{ color:#e74c3c; }}
  .fx-ornn {{ background:rgba(200,170,110,0.1); border:1px dashed rgba(200,170,110,0.4);
    border-radius:8px; padding:10px 14px; margin-top:10px; color:var(--gold-light); }}
  .fx hr {{ border:none; border-top:1px dashed rgba(200,170,110,0.3); margin:12px 0; }}
  .build-flow {{ display:flex; gap:10px; align-items:center; flex-wrap:wrap; }}
  .build-node {{ display:flex; flex-direction:column; align-items:center; gap:4px; width:84px;
    text-align:center; transition:transform 0.25s; }}
  a.build-node:hover {{ transform:translateY(-4px); }}
  .build-node img {{ width:48px; height:48px; border-radius:8px; border:2px solid rgba(200,170,110,0.35);
    background:#1e2328; object-fit:cover; }}
  .build-node.current img {{ border-color:var(--gold); box-shadow:0 0 12px rgba(200,170,110,0.5); }}
  .bn-name {{ font-size:0.72em; color:var(--gold-light); line-height:1.3; }}
  .bn-gold {{ font-size:0.68em; color:#f1c40f; }}
  .arrow {{ color:var(--gold); font-size:1.3em; padding:0 2px; }}
  .build-note {{ color:var(--dim); font-size:0.8em; font-style:italic; margin-top:8px; }}
  .role-tag {{ display:inline-block; font-size:0.72em; padding:3px 12px; border-radius:10px; margin-right:6px; font-weight:bold; }}
  .r-战士 {{ background:rgba(192,57,43,0.2); color:#ec7063; }}
  .r-法师 {{ background:rgba(155,89,182,0.2); color:#bb8fce; }}
  .r-刺客 {{ background:rgba(230,126,34,0.2); color:#f39c12; }}
  .r-射手 {{ background:rgba(52,152,219,0.2); color:#5dade2; }}
  .r-坦克 {{ background:rgba(39,174,96,0.2); color:#58d68d; }}
  .r-辅助 {{ background:rgba(241,196,15,0.2); color:#f7dc6f; }}
  .comp-text {{ line-height:1.8; color:var(--text); font-size:0.92em; margin:10px 0; }}
  .champ-links {{ display:flex; gap:8px; flex-wrap:wrap; margin-top:8px; }}
  .champ-link {{ display:inline-block; background:rgba(52,152,219,0.12); border:1px solid rgba(52,152,219,0.35);
    color:#5dade2; border-radius:16px; padding:4px 14px; font-size:0.82em; transition:all 0.25s; }}
  .champ-link:hover {{ background:rgba(52,152,219,0.28); transform:translateY(-2px); }}
  .champ-plain {{ display:inline-block; border:1px solid rgba(160,155,140,0.3); color:var(--dim);
    border-radius:16px; padding:4px 14px; font-size:0.82em; }}
  .no-data {{ color:var(--dim); font-style:italic; font-size:0.85em; opacity:0.7; }}
  footer {{ text-align:center; padding:24px; color:var(--dim); font-size:0.78em; border-top:1px solid rgba(200,170,110,0.2); }}
  @media(max-width:600px) {{ .hero {{ flex-direction:column; }} }}
</style>
</head>
<body>
<nav class="top-nav">
  <a href="../index.html">🏠 首页</a>
  <a href="../lol_items.html">⚔ 装备总览</a>
  <a href="../lol_item_stats_guide.html">📜 属性详解</a>
  <div class="nav-arrows">{prev_link}{next_link}</div>
</nav>
<div class="wrap">
  <div class="hero">
    <img class="hero-img" src="../assets/item/{id}.png" alt="{name}" onerror="this.style.visibility='hidden'">
    <div>
      <h1>{name}</h1>
      {plaintext_html}
      <div class="badges">
        <span class="badge b-cat">{category}</span>
        <span class="badge b-release">📅 {release}</span>
        <span class="badge b-cd">⏱ 冷却: {cooldown}</span>
        {status_badge}
      </div>
      <div class="gold-line"><span>💰 购买: {g_total}</span><span>基础: {g_base}</span><span>出售: {g_sell}</span></div>
      {tags_html}
    </div>
  </div>

  <div class="section">
    <h2>属性加成</h2>
    {stats_html}
  </div>

  <div class="section">
    <h2>效果详情</h2>
    <div class="fx"><p>{desc_html}</p></div>
  </div>

  <div class="section">
    <h2>合成路线</h2>
    {build_html}
  </div>

  {guide_section}

</div>
<footer>装备数据来源：Riot Games Data Dragon v{version}（中文简体）· 适配分析基于版本主流出装，实际出装请根据对局灵活调整</footer>
</body>
</html>
"""


def main():
    print("获取装备数据...")
    data = json.loads(urllib.request.urlopen(ITEM_URL, context=ctx).read())
    raw = data["data"]
    print("装备总数:", len(raw))

    # 全量装备(含变身装备如魔切、已移除装备如暮刃/狂风之力, 保证英雄页/合成路线链接可达)
    purchasable = []
    for iid, info in raw.items():
        if info.get("name"):
            purchasable.append((iid, info))

    # 分配文件名: 峡谷可买 > 峡谷可用(变身) > 其他; 重名加ID后缀
    def naming_rank(x):
        info = x[1]
        if info.get("gold", {}).get("purchasable") and info.get("maps", {}).get("11", False):
            return 0
        if info.get("maps", {}).get("11", False):
            return 1
        return 2

    pages = {}
    used = set()
    ordered_for_naming = sorted(purchasable, key=naming_rank)
    for iid, info in ordered_for_naming:
        fn = sanitize_filename(info["name"])
        if fn in used:
            fn = "{}_{}".format(fn, iid)
        used.add(fn)
        pages[iid] = fn + ".html"
    print("可购买装备:", len(pages))

    # 英雄文件映射
    champ_map = {}
    for f in os.listdir(os.path.join(BASE, "champions")):
        m = re.match(r"^\d{3}_(.+)\.html$", f)
        if m:
            champ_map[m.group(1)] = f

    # 排序(与总览一致)用于上下件导航
    order = sorted(purchasable, key=lambda x: get_category_sort_key({
        "tags": x[1].get("tags", []), "name": x[1].get("name", ""),
        "gold_total": x[1].get("gold", {}).get("total", 0)}))

    os.makedirs(ITEMS_DIR, exist_ok=True)
    os.makedirs(ASSET_ITEM, exist_ok=True)

    # 预下载本件图标
    for iid in pages:
        fetch_icon(iid)

    def category_name(info, gold_total):
        tags = info.get("tags", [])
        name = info.get("name", "")
        if "Boots" in tags or "靴" in name or "胫甲" in name:
            return "鞋子"
        if gold_total >= 2500:
            return "传说装备"
        if gold_total >= 1000:
            return "史诗装备"
        return "基础装备"

    n_gen = 0
    for idx, (iid, info) in enumerate(order):
        gold = info.get("gold", {})
        g_total = gold.get("total", 0)
        name = info["name"]
        tags = info.get("tags", [])
        stat_lines = build_stats_lines(info.get("stats", {}))
        desc_raw = info.get("description", "")
        desc_html = sanitize_desc(desc_raw) if desc_raw.strip() else ""
        if not desc_html:
            desc_html = '<span class="no-data">该装备暂无详细效果描述（消耗品/特殊道具）</span>'

        maps = info.get("maps", {})
        modes = info.get("modes", [])
        disabled = not maps.get("11", False) or ("Arena" in tags)
        if not maps.get("11", False):
            reason = "仅限" + "/".join(modes) + "模式" if modes else "召唤师峡谷不可用"
        elif "Arena" in tags:
            reason = "斗技场专属装备"
        else:
            reason = ""
        status_badge = ('<span class="badge b-off">🔴 国服已停用 · {}</span>'.format(reason)
                        if disabled else '<span class="badge b-on">🟢 国服启用</span>')

        tags_html = ""
        if tags:
            tags_html = ('<div class="badges" style="margin-top:8px">' +
                         "".join('<span class="badge" style="background:rgba(160,155,140,0.15);color:#d3cbb9;border-color:rgba(160,155,140,0.3)">{}</span>'.format(
                             TAG_CN.get(t, t)) for t in tags) + "</div>")

        stats_html = ('<div class="stats-grid">' +
                      "".join('<div class="stat-cell">{}</div>'.format(s) for s in stat_lines) +
                      "</div>") if stat_lines else '<div class="no-data">无属性加成</div>'

        # 合成路线
        from_ids = info.get("from", [])
        to_ids = info.get("to", [])
        parts = []
        if from_ids:
            parts.append('<div style="display:flex;gap:8px;flex-wrap:wrap">' +
                         "".join(node_html(f, raw, pages) for f in from_ids) + "</div>")
            parts.append('<span class="arrow">➜</span>')
        parts.append('<div style="display:flex;gap:8px"><a class="build-node current" href="{}"><img src="../assets/item/{}.png"><span class="bn-name">{}</span><span class="bn-gold">💰{}</span></a></div>'.format(
            pages[iid], iid, name, g_total))
        if to_ids:
            parts.append('<span class="arrow">➜</span>')
            parts.append('<div style="display:flex;gap:8px;flex-wrap:wrap">' +
                         "".join(node_html(t, raw, pages) for t in to_ids) + "</div>")
        build_html = '<div class="build-flow">' + "".join(parts) + "</div>"
        if not from_ids:
            build_html += '<div class="build-note">基础装备：直接购买，无需合成</div>'
        if not to_ids:
            build_html += '<div class="build-note">终极装备：无法继续合成升级</div>'

        # 适配分析
        guide = ITEM_GUIDE.get(iid, {})
        if guide:
            roles_html = "".join('<span class="role-tag r-{}">{}</span>'.format(r, r) for r in guide.get("roles", []))
            comp = guide.get("comp", "")
            champs = guide.get("champions", "")
            guide_section = ('<div class="section"><h2>适配分析</h2>'
                             '<div>{}</div>'.format(roles_html) +
                             ('<div class="comp-text">🎯 {}</div>'.format(comp) if comp else "") +
                             ('<div class="champ-links">推荐英雄：{}</div>'.format(champ_link_html(champs, champ_map)) if champs else "") +
                             "</div>")
        else:
            guide_section = ('<div class="section"><h2>适配分析</h2>'
                             '<div class="no-data">暂无适配分析（该装备为组件/特殊道具，或数据未收录）</div></div>')

        # 上下件导航
        prev_link = next_link = '<span class="no-data">—</span>'
        if idx > 0:
            p_iid, p_info = order[idx - 1]
            prev_link = '<a href="{}">← {}</a>'.format(pages[p_iid], p_info["name"])
        if idx < len(order) - 1:
            n_iid, n_info = order[idx + 1]
            next_link = '<a href="{}">{} →</a>'.format(pages[n_iid], n_info["name"])

        plaintext = info.get("plaintext", "")
        plaintext_html = '<p class="plaintext">{}</p>'.format(plaintext) if plaintext else ""

        html = PAGE_TMPL.format(
            name=name, id=iid, prev_link=prev_link, next_link=next_link,
            plaintext_html=plaintext_html,
            category=category_name(info, g_total),
            release=RELEASE_DATES.get(iid, "—"),
            cooldown=parse_cooldown(clean_html(desc_raw)),
            status_badge=status_badge,
            g_total=g_total, g_base=gold.get("base", 0), g_sell=gold.get("sell", 0),
            tags_html=tags_html, stats_html=stats_html, desc_html=desc_html,
            build_html=build_html, guide_section=guide_section, version=VERSION,
        )
        with open(os.path.join(ITEMS_DIR, pages[iid]), "w", encoding="utf-8") as f:
            f.write(html)
        n_gen += 1

    print("生成装备详情页:", n_gen)

    # 输出 id→文件名 映射供总览页使用
    with open(os.path.join(BASE, "item_pages.json"), "w", encoding="utf-8") as f:
        json.dump(pages, f, ensure_ascii=False, indent=1)
    print("item_pages.json 已写入")


if __name__ == "__main__":
    main()
