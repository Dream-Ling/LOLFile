# -*- coding: utf-8 -*-
"""
扩充 index.html（第二批）：按英雄/装备独立详情页模式生成
  1. classes/  6大英雄职业页（细分流派+核心属性+推荐符文+代表装备+该职业全部英雄）
  2. monsters/ 16个野怪与史诗资源页（男爵/远古龙/元素亚龙/龙魂/先锋/巢虫/阿塔坎/buff等）
  3. modes/    7个游戏模式页
  4. basics/   6个游戏基础机制页（防御塔/兵线/视野/经济/地图/阶段）
  5. 更新 index.html：新增 08-11 板块（工具板块顺延为12）、统计栏扩展、工具表新增行
运行: py generate_gameplay_pages.py
"""
import os
import re
import sys
import json

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from champion_data import CHAMPIONS

# ============ 映射 ============

def build_champ_map():
    cmap = {}
    for f in os.listdir(os.path.join(BASE, "champions")):
        m = re.match(r"^(\d{3})_(.+)\.html$", f)
        if not m:
            continue
        name = m.group(2)
        info = next((c for c in CHAMPIONS if c["name"] == name), None)
        if info:
            cmap[name] = {"name": name, "file": f, "en": info["en"], "title": info.get("title", ""),
                          "role": info.get("role", ""), "release": info.get("release", "")}
    return cmap

CMAP = build_champ_map()
CHAMPS = sorted(CMAP.values(), key=lambda c: c["file"])  # 按编号排序

def build_item_maps():
    """items/ 文件名与图标ID映射"""
    name2file = {}
    for f in os.listdir(os.path.join(BASE, "items")):
        if not f.endswith(".html"):
            continue
        name = re.sub(r"_\d{4,}$", "", f[:-5])
        if name not in name2file:
            name2file[name] = f
    name2id = {}
    try:
        idmap = json.load(open(os.path.join(BASE, "item_pages.json"), encoding="utf-8"))
        for iid, f in idmap.items():
            name = re.sub(r"_\d{4,}$", "", f[:-5])
            if name not in name2id:
                name2id[name] = iid
    except Exception:
        pass
    return name2file, name2id

ITEM2FILE, ITEM2ID = build_item_maps()

def stat_tiles(names):
    tiles = []
    for n in names:
        if os.path.exists(os.path.join(BASE, "stats", n + ".html")):
            tiles.append('<a class="tile" href="../stats/{n}.html"><div class="fallback">📜</div>'
                         '<span class="t-name">{n}</span></a>'.format(n=n))
    return tiles

def rune_tiles(names):
    tiles = []
    for n in names:
        if os.path.exists(os.path.join(BASE, "runes", n + ".html")):
            tiles.append('<a class="tile" href="../runes/{n}.html"><div class="fallback">📖</div>'
                         '<span class="t-name">{n}</span></a>'.format(n=n))
    return tiles

def item_tiles(names):
    tiles, missing = [], []
    for n in names:
        f = ITEM2FILE.get(n)
        iid = ITEM2ID.get(n)
        if f and iid:
            tiles.append('<a class="tile" href="../items/{f}"><img src="../assets/item/{i}.png" '
                         'onerror="this.outerHTML=\'<div class=\\\'fallback\\\'>⚔</div>\'">'
                         '<span class="t-name">{n}</span></a>'.format(f=f, i=iid, n=n))
        else:
            missing.append(n)
    return tiles, missing

def champ_grid(champs):
    tiles = []
    for c in champs:
        tiles.append(
            '<a class="tile" href="../champions/{f}" title="{t}"><img src="../assets/champion/{e}.png" '
            'onerror="this.outerHTML=\'<div class=\\\'fallback\\\'>{fb}</div>\'">'
            '<span class="t-name">{n}</span><span class="t-meta">{t}</span></a>'.format(
                f=c["file"], t=c["title"], e=c["en"], fb=c["name"][0], n=c["name"]))
    return tiles

def region_tile(name):
    if os.path.exists(os.path.join(BASE, "regions", name + ".html")):
        return '<a class="tile" href="../regions/{n}.html"><div class="fallback">🗺</div><span class="t-name">{n}</span></a>'.format(n=name)
    return ""

# ============ 模板 ============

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
  ul.detail{list-style:none;padding:0}
  ul.detail li{padding:6px 0 6px 20px;position:relative;line-height:1.7;font-size:0.9em;color:var(--dim)}
  ul.detail li::before{content:'◆';position:absolute;left:2px;color:var(--gold);font-size:0.7em;top:10px}
  .sub-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
  .sub-card{background:rgba(0,90,130,0.08);border:1px solid rgba(200,170,110,0.18);border-radius:10px;padding:14px}
  .sub-card .s-name{color:var(--gold-light);font-weight:600;font-size:0.92em;margin-bottom:6px}
  .sub-card .s-desc{color:var(--dim);font-size:0.8em;line-height:1.7}
  .sub-card .s-ex{color:#5dade2;font-size:0.75em;margin-top:6px}
  .grid-tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:12px}
  .grid-tiles.champs{grid-template-columns:repeat(auto-fill,minmax(120px,1fr))}
  .tile{display:flex;flex-direction:column;align-items:center;gap:6px;background:var(--card);border:1px solid rgba(200,170,110,0.15);border-radius:10px;padding:14px 8px;transition:all .25s;text-align:center}
  a.tile:hover{background:var(--card-hover);border-color:var(--gold);transform:translateY(-3px)}
  .tile img{width:52px;height:52px;border-radius:50%;border:2px solid rgba(200,170,110,0.3);object-fit:cover;transition:border-color .25s}
  a.tile:hover img{border-color:var(--gold)}
  .tile .t-name{font-size:0.84em;color:var(--gold-light)}
  .tile .t-meta{font-size:0.66em;color:var(--dim)}
  .fallback{display:flex;width:52px;height:52px;border-radius:50%;border:2px solid rgba(200,170,110,0.3);background:#1e2328;color:var(--gold);align-items:center;justify-content:center;font-size:1.2em}
  footer{text-align:center;padding:24px;color:var(--dim);font-size:0.78em;border-top:1px solid rgba(200,170,110,0.2)}
"""

PAGE_TPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>{css}</style></head>
<body>
{nav}
<div class="wrap">
  <div class="hero">
    <div class="hero-emblem" style="background:{color}">{icon}</div>
    <div>
      <h1>{name}</h1>
      <p class="sub">{en}</p>
      <div class="badges">{badges}</div>
    </div>
  </div>
{sections}
</div>
<footer>{footer}</footer>
</body></html>"""

def render_page(path, title, nav, icon, color, name, en, badges, sections, footer):
    sec_html = ""
    for h2, inner in sections:
        sec_html += '  <div class="section">\n    <h2>{}</h2>\n    {}\n  </div>\n'.format(h2, inner)
    html = PAGE_TPL.format(title=title, css=COMMON_CSS, nav=nav, icon=icon, color=color,
                           name=name, en=en, badges=badges, sections=sec_html, footer=footer)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

def top_nav(prev_l, next_l):
    return ('<nav class="top-nav"><a href="../index.html">🏠 首页</a>'
            '<div class="nav-arrows">{}{}</div></nav>').format(prev_l, next_l)

def ul(items):
    return "<ul class='detail'>{}</ul>".format("".join("<li>{}</li>".format(d) for d in items))

# ============ 数据：英雄职业 ============
# (name, en, icon, color, desc, subclasses[(名称,说明,示例)], core_stats, runes, items)
CLASSES = [
 ("战士", "Fighter", "🥊", "#e67e22",
  "介于坦克与刺客之间的近战职业，兼具持续输出与生存能力。战士通常活跃在上路与野区，是前排承伤与切后排的双重威胁。",
  [("重装战士 Juggernaut", "极高生命与伤害，但机动性差，贴身后毁天灭地", "德莱厄斯、阿特罗克斯、蒙多医生"),
   ("斗士 Skirmisher", "单挑王者，依靠小规模拉扯与护盾持续输出", "菲奥娜、锐雯、贾克斯"),
   ("突进战士 Diver", "拥有突进技能，直取后排但不耐久", "赵信、艾瑞莉娅、赫卡里姆")],
  ["攻击力", "生命值", "护甲"], ["征服者", "不灭之握", "致命节奏"],
  ["黑色切割者", "斯特拉克的挑战护手", "破败王者之刃"]),
 ("法师", "Mage", "✨", "#9b59b6",
  "以法术强度与技能循环为核心的输出职业，多活跃于中路。法师依靠技能射程与控制主导团战节奏。",
  [("爆发法师 Burst", "一套技能瞬间秒杀脆皮", "维迦、乐芙兰、辛德拉"),
   ("控制法师 Control", "以范围控制与持续伤害主导团战", "奥莉安娜、维克托、泽拉斯"),
   ("战斗法师 Battlemage", "中距离缠斗，持续输出与自保兼备", "瑞兹、弗拉基米尔、卡萨丁"),
   ("炮台法师 Artillery", "超远射程消耗，安全输出", "泽拉斯、维克斯、拉克丝")],
  ["法术强度", "法力值", "技能急速"], ["奥术彗星", "召唤艾黎", "相位猛冲"],
  ["灭世者的死亡之帽", "卢登的回声", "中娅沙漏"]),
 ("刺客", "Assassin", "🗡", "#8b0000",
  "以瞬间爆发与高机动性著称的猎杀者。刺客的目标只有一个：在团战开始前或开始时精准秒杀敌方核心输出。",
  [("中路刺客", "高爆发突进，专杀后排", "劫、阿卡丽、泰隆"),
   ("打野刺客", "野区游走，Gank收割", "卡兹克、雷恩加尔、伊芙琳"),
   ("法师刺客", "AP爆发一套带走", "乐芙兰、菲兹、艾克")],
  ["穿甲", "法术穿透", "技能急速"], ["电刑", "黑暗收割", "先攻"],
  ["德拉克萨的暮刃", "影焰", "赛瑞尔达的怨恨"]),
 ("射手", "Marksman", "🏹", "#f1c40f",
  "团队的核心物理持续输出，依靠普攻与暴击在安全距离输出成吨伤害。射手是后期团战的最强火力，也是最需要保护的位置。",
  [("暴击射手", "依赖攻速暴击的持续炮台", "金克丝、崔丝塔娜、希维尔"),
   ("技能射手", "依靠技能与普攻混合输出", "伊泽瑞尔、卢锡安、厄运小姐"),
   ("大核射手", "后期成长型，装备成型质变", "薇恩、卡莎、克格莫")],
  ["攻击力", "攻击速度", "暴击率"], ["强攻", "致命节奏", "迅捷步法"],
  ["无尽之刃", "幻影之舞", "多米尼克领主的致意"]),
 ("坦克", "Tank", "🛡", "#27ae60",
  "团队的钢铁前排。坦克以极高的生命值与双抗吸收伤害，并依靠控制技能为队友创造输出空间。",
  [("先锋坦克 Vanguard", "强开团先手，冲入敌阵", "瑟庄妮、诺提勒斯、加里奥"),
   ("守护坦克 Warden", "贴身保排，反手控制", "布隆、塔里克、波比"),
   ("法坦", "兼具法术输出的前排", "塞恩、茂凯、奥恩")],
  ["生命值", "护甲", "魔法抗性"], ["余震", "不灭之握", "守护者"],
  ["日炎圣盾", "兰顿之兆", "自然之力"]),
 ("辅助", "Support", "💙", "#3498db",
  "团队的大脑与保姆。辅助牺牲经济换取视野控制、增益保护与先手开团，是下路对线与团战节奏的隐形发动机。",
  [("增益辅助 Enchanter", "治疗护盾增益，强化队友", "璐璐、索拉卡、娑娜"),
   ("控制辅助 Catcher", "先手控制，发起团战", "锤石、蕾欧娜、莫甘娜"),
   ("游走辅助 Roamer", "全图游走支援", "巴德、派克")],
  ["技能急速", "生命值", "法力回复"], ["召唤艾黎", "守护者", "冰川增幅"],
  ["舒瑞娅的战歌", "月石再生器", "骑士之誓"]),
]

# ============ 数据：野怪与史诗资源 ============
# (name, en, icon, color, type_label, desc, details, stats, extra_links)
MONSTERS = [
 ("纳什男爵", "Baron Nashor", "🐍", "#8e44ad", "史诗野怪",
  "全游戏最重要的中立资源。20:00于上路河道男爵坑刷新，需要全队合力击杀。",
  ["击杀后全队获得「男爵之手」增益：大幅提升攻击力与法术强度", "附近攻城小兵获得强化，推塔效率质变", "增益持续约3分钟，回城时间缩短", "被抢（偷）风险极高，需做好视野与拉扯", "游戏中期终结比赛的核心资源"],
  ["攻击力", "法术强度"], []),
 ("远古巨龙", "Elder Dragon", "🐲", "#c0392b", "史诗野怪",
  "元素亚龙轮换结束后（约25:00起）在龙坑刷新的终极巨龙，终结比赛的最后钥匙。",
  ["全队获得「远古龙魂」：攻击附带灼烧伤害", "对生命值低于一定比例的敌人直接处决", "增益持续时间后，远古巨龙周期性重新刷新", "拿到远古龙的一方通常直接发起决胜团"],
  [], []),
 ("炼狱亚龙", "Infernal Drake", "🔥", "#e74c3c", "元素亚龙",
  "攻击性最强的元素亚龙，前期击杀即可获得永久团队属性。",
  ["击杀后全队永久获得自适应之力（AD/AP）", "炼狱龙魂：造成伤害时引发爆炸", "轮换制刷新，约每5分钟一条", "前期战斗力提升最直观的资源"],
  ["攻击力", "法术强度"], []),
 ("山脉亚龙", "Mountain Drake", "⛰", "#8d6e63", "元素亚龙",
  "防御型元素亚龙，为团队提供永久双抗。",
  ["击杀后全队永久获得护甲与魔法抗性", "山脉龙魂：周期性获得基于额外生命值的护盾", "对抗AD/AP阵容都有稳定收益"],
  ["护甲", "魔法抗性", "护盾"], []),
 ("海洋亚龙", "Ocean Drake", "🌊", "#1abc9c", "元素亚龙",
  "续航型元素亚龙，强化团队的持续作战能力。",
  ["击杀后全队获得生命回复（回复已损失生命值）", "海洋龙魂：对敌人造成伤害时回复自身生命", "拉扯战与消耗战的隐形优势"],
  ["生命回复"], []),
 ("云端亚龙", "Cloud Drake", "💨", "#00b4d8", "元素亚龙",
  "机动型元素亚龙，强化转线与技能循环。",
  ["击杀后全队获得移动速度与终极技能急速", "云端龙魂：技能命中敌人后爆发性移速", "支援与团战走位的节奏引擎"],
  ["移动速度", "技能急速"], []),
 ("海克斯亚龙", "Hextech Drake", "⚙", "#3498db", "元素亚龙",
  "科技感十足的功能型亚龙，强化输出频率。",
  ["击杀后全队获得攻击速度与技能急速", "海克斯龙魂：攻击与技能触发连锁闪电并减速敌人", "对拼与追击双重增强"],
  ["攻击速度", "技能急速", "减速"], []),
 ("化学科技亚龙", "Chemtech Drake", "🧪", "#2ecc71", "元素亚龙",
  "祖安炼金科技孕育的异形亚龙，强化团队韧性。",
  ["击杀后全队获得韧性、治疗与护盾强度", "化学科技龙魂：濒死时短暂复活并回复部分状态", "翻盘与团战容错的保障"],
  ["韧性", "复活"], []),
 ("龙魂", "Dragon Soul", "🔮", "#f1c40f", "地图机制",
  "率先击杀4条元素亚龙的队伍，全队永久获得对应属性的龙魂。",
  ["炼狱龙魂：伤害引发爆炸", "山脉龙魂：周期性获得护盾", "海洋龙魂：造成伤害回复生命", "云端龙魂：技能命中爆发移速", "海克斯龙魂：连锁闪电减速", "化学科技龙魂：濒死短暂复活", "龙魂产生后，龙坑由远古巨龙接管"],
  [], []),
 ("峡谷先锋", "Rift Herald", "🦏", "#7f8c8d", "史诗野怪",
  "14:00于男爵坑刷新的推塔利器（此前5:00-14:00为虚空巢虫）。",
  ["先锋背部有「凝视之眼」，攻击眼睛造成巨额伤害", "击杀掉落「峡谷先锋之眼」，主动使用召唤先锋", "先锋冲锋对防御塔造成大量伤害，并击飞敌人", "一血塔与前期地图控制权的核心", "仅存在一只，14:00前未被击杀会自行消失"],
  [], []),
 ("虚空巢虫", "Voidgrubs", "🪱", "#6f42c1", "史诗野怪",
  "S14赛季新增的早期资源：5:00与8:00分两批在男爵坑刷新（每批3只）。",
  ["击杀获得层数增益：普攻与技能对建筑造成持续腐蚀伤害", "层数越高推塔越快，集齐6层获得强化效果", "争夺前期一血塔的焦点", "14:00后被峡谷先锋接替"],
  [], []),
 ("阿塔坎", "Atakhan", "👹", "#c0392b", "史诗野怪",
  "2025赛季新增的史诗级资源，栖息在河道中的巨型虚空生物。",
  ["20:00在上半或下半河道随机位置刷新", "形态由此前对局的击杀与伤害风格决定：毁灭形态（进攻增益）/恩泽形态（防御增益）", "击杀后全队获得对应形态的强力增益", "刷新位置掉落「血玫瑰」，拾取强化线上作战", "S15赛季地图资源体系的核心新增"],
  [], []),
 ("苍蓝雕纹魔像（蓝Buff）", "Blue Sentinel", "🔵", "#2980b9", "大型野怪",
  "野区两侧的蓝色魔像，击杀者获得「洞察徽记」。",
  ["获得技能急速与大幅法力回复（含命中回蓝）", "持续约90秒，死亡后增益转移给击杀者", "开局1:30刷新，重生约5分钟", "法师型打野与中单的必争资源"],
  ["技能急速", "法力回复"], []),
 ("绯红印记树魔（红Buff）", "Red Brambleback", "🔴", "#c0392b", "大型野怪",
  "野区两侧的绯红树魔，击杀者获得「燃烧徽记」。",
  ["普攻附带灼烧伤害与减速效果", "脱离战斗后持续回复生命", "持续约120秒，死亡后增益转移", "Gank与粘人输出的天然加持"],
  ["减速", "生命回复"], []),
 ("峡谷迅捷蟹", "Rift Scuttler", "🦀", "#16a085", "中立生物",
  "河道中最和平的生物：不会攻击，被打只会逃跑。",
  ["击杀后该河道区域出现视野神龛与加速区域（持续约90秒）", "提供河道视野与团队机动性", "3:30于两处河道各刷新一只", "打野与中路前期视野争夺的友好资源"],
  ["视野范围", "移动速度"], []),
 ("基础野怪营地", "Jungle Camps", "🌲", "#27ae60", "野区营地",
  "野区的经济基础：魔沼蛙、暗影狼、猛禽群与石甲虫营地。",
  ["开局1:30刷新，击杀后约2分15秒重生", "魔沼蛙：高血量单体，适合单体输出", "暗影狼：群体野怪，AOE清野更快", "猛禽群（F6）：数量最多，考验清野效率", "石甲虫：击杀大型个体后分裂为小个体", "提供经验、金币与野区发育节奏"],
  [], []),
]

# ============ 数据：游戏模式 ============
# (name, en, icon, color, tag, desc, details, extra_links)
MODES = [
 ("召唤师峡谷", "Summoner's Rift", "🏔", "#27ae60", "常驻模式 · 5v5",
  "英雄联盟的核心模式：三条兵线与四片野区的经典对战，摧毁敌方水晶枢纽获胜。",
  ["外塔/内塔/高地塔、水晶与水晶枢纽的层级建筑体系", "峡谷先锋、虚空巢虫、元素亚龙、阿塔坎、男爵等中立资源", "青铜至王者的排位段位体系", "标准对局时长约25-40分钟", "上路/打野/中路/下路/辅助五个位置分工"],
  []),
 ("极地大乱斗", "ARAM (Howling Abyss)", "❄", "#3498db", "常驻模式 · 5v5",
  "嚎哭深渊（弗雷尔卓德冰桥）上的单线随机英雄大乱斗，节奏快、团战密集。",
  ["英雄随机分配，可消耗重掷点数更换", "单一兵线，无野区无回城（阵亡后才能购物）", "专属召唤师技能：清晰术与标记/冲刺", "开局即满级经济节奏，团战一触即发", "嚎哭深渊位于弗雷尔卓德"],
  ["弗雷尔卓德"]),
 ("斗魂竞技场", "Arena", "🏟", "#e67e22", "常驻模式 · 2v2v2v2",
  "S13夏季推出的轮转角斗：8支队伍16名玩家在环形角斗场中捉对厮杀。",
  ["回合制2v2对决，败者淘汰、胜者晋级", "回合间选择「强化符文」大幅改变英雄玩法", "棱彩级强化提供质变效果", "角斗场中央的危险区域（荆棘/火焰）改变站位", "节奏紧凑，单局约15-20分钟"],
  []),
 ("无限火力", "ARURF", "⚡", "#f1c40f", "限时轮换 · 5v5",
  "技能几乎零冷却、无资源消耗的高速狂欢模式，随机英雄无限乱斗。",
  ["冷却缩减80%以上，技能无消耗", "移动速度、攻速与金币获取大幅提升", "英雄随机分配（ARURF）", "技能乱飞、节奏爆炸的娱乐首选"],
  []),
 ("克隆大作战", "One for All", "👥", "#9b59b6", "限时轮换 · 5v5",
  "全队五人使用同一英雄的模式，技能联动的奇观实验室。",
  ["全队投票选择英雄，五人共用", "同一英雄的技能联动产生恐怖效果", "不定期限时开放"],
  []),
 ("终极魔典", "Ultimate Spellbook", "📕", "#00b4d8", "限时轮换 · 5v5",
  "用其他英雄的终极技能替换一个召唤师技能，体验双大招套路。",
  ["开局从随机大招池中选择一个终极技能", "本体大招+借来大招的组合玩法", "各类奇葩套路的诞生地"],
  []),
 ("云顶之弈", "Teamfight Tactics", "♟", "#f39c12", "常驻模式 · 自走棋",
  "英雄联盟宇宙下的8人对战自走棋，独立的策略棋类玩法。",
  ["购买棋子、组合羁绊、排兵布阵", "每回合自动战斗，败方扣血", "装备合成与阵容运营的深度策略", "独立的排位段位与赛季体系"],
  []),
]

# ============ 数据：游戏基础机制 ============
# (name, en, icon, color, desc, details, stats, items)
BASICS = [
 ("防御塔与建筑", "Turrets & Structures", "🗼", "#3498db",
  "召唤师峡谷的骨架：防御塔、水晶与水晶枢纽构成每条战线的攻防层级。",
  ["每条兵线依次为：外塔、内塔、高地塔", "14:00前外塔有5层镀层，每层提供团队金币，血量随时间衰减", "防御塔对英雄的伤害逐次递增，越塔风险极高", "摧毁高地水晶后，己方每波兵线出现超级兵", "基地由两座门牙塔守护，摧毁水晶枢纽即获胜"],
  [], []),
 ("兵线", "Minions & Waves", "⚔", "#cd912e",
  "每30秒自动出发的小兵波次，是经济、经验与推塔的载体。",
  ["首波兵线1:05出发，之后每30秒一波", "兵种：近战兵（厚血）、法师兵（远程）、攻城兵（炮车，按规律出现）", "水晶被破后该路每波出现超级兵", "补刀（最后一击）是核心经济来源", "兵线处理三策略：控线冻结、快推清线、慢推囤线"],
  [], []),
 ("视野与守卫", "Vision & Wards", "👁", "#00b4d8",
  "信息就是生命：视野系统决定了你能看到什么，以及敌人看不到什么。",
  ["黄色饰品（图腾守卫）：放置隐形守卫提供视野", "红色饰品（扫描）：探测并排除敌方守卫", "蓝色饰品（远视）：超远距离放置可见守卫", "控制守卫：显形并禁用附近敌方守卫，双方视野争夺的核心", "草丛提供隐蔽，进入即消失于敌方视野"],
  ["视野范围"], ["控制守卫"]),
 ("经济与经验", "Gold & Experience", "💰", "#f1c40f",
  "补刀、击杀与被动收入构成的经济系统，以及决定等级压制的经验体系。",
  ["补刀金币：近战兵>法师兵，攻城兵与超级兵最高", "被动收入随游戏时间持续累积", "击杀金币按参与助攻分摊", "连续击杀叠加悬赏，死亡后悬赏由击杀方团队分摊", "经验来源于小兵、野怪与击杀，等级压制直接决定对拼胜负"],
  ["金币获取"], []),
 ("地图结构", "Map Layout", "🗺", "#27ae60",
  "召唤师峡谷的空间布局：三路、四野区、两河道与双方基地。",
  ["上中下三条兵线旋转对称分布", "四片野区各含蓝红Buff与基础营地", "上河道男爵坑、下河道龙坑", "泉水：快速回复生命法力+商店+免伤", "高地墙与基地入口的攻防咽喉"],
  [], []),
 ("游戏阶段与运营", "Game Phases", "📈", "#9b59b6",
  "一局游戏的节奏脉络：前期对线、中期资源争夺与后期决胜。",
  ["前期（0-14分钟）：对线发育、巢虫争夺、首塔经济", "中期（14-25分钟）：先锋/亚龙/阿塔坎争夺，转线与抱团", "后期（25分钟+）：男爵与远古龙决战、41分推与抱团决策", "资源置换：用小龙换峡谷先锋、用塔换塔", "兵线运营：带线牵制与回防时机的博弈"],
  [], []),
]

# ============ 生成函数 ============

def gen_class_pages():
    cdir = os.path.join(BASE, "classes")
    os.makedirs(cdir, exist_ok=True)
    files = [c[0] + ".html" for c in CLASSES]
    miss_items = []
    for i, (name, en, icon, color, desc, subs, core_stats, runes, items) in enumerate(CLASSES):
        prev_l = '<a href="{}">← {}</a>'.format(files[i-1], CLASSES[i-1][0]) if i > 0 else ""
        next_l = '<a href="{}">{} →</a>'.format(files[i+1], CLASSES[i+1][0]) if i < len(CLASSES)-1 else ""
        badges = ('<span class="badge" style="border-color:{c};color:{c}">{i} 英雄职业</span>'
                  '<span class="badge">英雄联盟定位体系</span>').format(c=color, i=icon)
        sections = [("职业定义", '<div class="desc-line">{}</div>'.format(desc))]
        sub_html = "".join('<div class="sub-card"><div class="s-name">{}</div><div class="s-desc">{}</div>'
                           '<div class="s-ex">代表：{}</div></div>'.format(s[0], s[1], s[2]) for s in subs)
        sections.append(("细分流派", '<div class="sub-list">{}</div>'.format(sub_html)))
        tiles = stat_tiles(core_stats)
        if tiles:
            sections.append(("核心属性", '<div class="grid-tiles">{}</div>'.format("".join(tiles))))
        rtiles = rune_tiles(runes)
        if rtiles:
            sections.append(("主流基石符文", '<div class="grid-tiles">{}</div>'.format("".join(rtiles))))
        itiles, miss = item_tiles(items)
        miss_items += miss
        if itiles:
            sections.append(("代表装备", '<div class="grid-tiles">{}</div>'.format("".join(itiles))))
        members = [c for c in CHAMPS if c["role"] == name]
        if members:
            sections.append(("该职业英雄（{}）".format(len(members)),
                             '<div class="grid-tiles champs">{}</div>'.format("".join(champ_grid(members)))))
        render_page(os.path.join(cdir, files[i]),
                    "{} | 英雄联盟职业定位详解".format(name),
                    top_nav(prev_l, next_l), icon, color, name, en, badges, sections,
                    "英雄联盟资料库 · 职业定位图鉴 · 点击卡片可查看英雄/符文/装备详情")
    return files, [len([c for c in CHAMPS if c["role"] == cl[0]]) for cl in CLASSES], miss_items

def gen_monster_pages():
    mdir = os.path.join(BASE, "monsters")
    os.makedirs(mdir, exist_ok=True)
    files = [m[0] + ".html" for m in MONSTERS]
    for i, (name, en, icon, color, tlabel, desc, details, stats, extra) in enumerate(MONSTERS):
        prev_l = '<a href="{}">← {}</a>'.format(files[i-1], MONSTERS[i-1][0]) if i > 0 else ""
        next_l = '<a href="{}">{} →</a>'.format(files[i+1], MONSTERS[i+1][0]) if i < len(MONSTERS)-1 else ""
        badges = ('<span class="badge" style="border-color:{c};color:{c}">{t}</span>'
                  '<span class="badge">野区与中立资源</span>').format(c=color, t=tlabel)
        sections = [("资源介绍", '<div class="desc-line">{}</div>'.format(desc)),
                    ("机制细节", ul(details))]
        tiles = stat_tiles(stats)
        extra_tiles = [region_tile(x) for x in extra]
        extra_tiles = [t for t in extra_tiles if t]
        if tiles or extra_tiles:
            sections.append(("相关机制", '<div class="grid-tiles">{}</div>'.format("".join(tiles + extra_tiles))))
        render_page(os.path.join(mdir, files[i]),
                    "{} | 英雄联盟野怪与资源详解".format(name),
                    top_nav(prev_l, next_l), icon, color, name, en, badges, sections,
                    "英雄联盟资料库 · 野怪与史诗资源 · 数值随版本调整，以游戏内为准")
    return files

def gen_mode_pages():
    odir = os.path.join(BASE, "modes")
    os.makedirs(odir, exist_ok=True)
    files = [m[0] + ".html" for m in MODES]
    for i, (name, en, icon, color, tag, desc, details, extra) in enumerate(MODES):
        prev_l = '<a href="{}">← {}</a>'.format(files[i-1], MODES[i-1][0]) if i > 0 else ""
        next_l = '<a href="{}">{} →</a>'.format(files[i+1], MODES[i+1][0]) if i < len(MODES)-1 else ""
        badges = ('<span class="badge" style="border-color:{c};color:{c}">{t}</span>'
                  '<span class="badge">英雄联盟游戏模式</span>').format(c=color, t=tag)
        sections = [("模式介绍", '<div class="desc-line">{}</div>'.format(desc)),
                    ("玩法要点", ul(details))]
        extra_tiles = [region_tile(x) for x in extra]
        extra_tiles = [t for t in extra_tiles if t]
        if extra_tiles:
            sections.append(("相关地区", '<div class="grid-tiles">{}</div>'.format("".join(extra_tiles))))
        render_page(os.path.join(odir, files[i]),
                    "{} | 英雄联盟游戏模式详解".format(name),
                    top_nav(prev_l, next_l), icon, color, name, en, badges, sections,
                    "英雄联盟资料库 · 游戏模式图鉴")
    return files

def gen_basic_pages():
    bdir = os.path.join(BASE, "basics")
    os.makedirs(bdir, exist_ok=True)
    files = [b[0] + ".html" for b in BASICS]
    miss_items = []
    for i, (name, en, icon, color, desc, details, stats, items) in enumerate(BASICS):
        prev_l = '<a href="{}">← {}</a>'.format(files[i-1], BASICS[i-1][0]) if i > 0 else ""
        next_l = '<a href="{}">{} →</a>'.format(files[i+1], BASICS[i+1][0]) if i < len(BASICS)-1 else ""
        badges = ('<span class="badge" style="border-color:{c};color:{c}">{i} 基础机制</span>'
                  '<span class="badge">召唤师峡谷规则</span>').format(c=color, i=icon)
        sections = [("机制介绍", '<div class="desc-line">{}</div>'.format(desc)),
                    ("要点细节", ul(details))]
        st = stat_tiles(stats)
        it, miss = item_tiles(items)
        miss_items += miss
        if st or it:
            sections.append(("相关链接", '<div class="grid-tiles">{}</div>'.format("".join(st + it))))
        render_page(os.path.join(bdir, files[i]),
                    "{} | 英雄联盟基础机制详解".format(name),
                    top_nav(prev_l, next_l), icon, color, name, en, badges, sections,
                    "英雄联盟资料库 · 游戏基础机制 · 数值随版本调整，以游戏内为准")
    return files, miss_items

# ============ 更新 index.html ============

def tile(href, title, icon, name, meta, meta_color):
    return ('<a class="champ-tile" href="{h}" title="{t}" style="padding:14px 6px 12px">'
            '<span style="font-size:1.6em;margin-bottom:6px">{i}</span><span class="tile-name">{n}</span>'
            '<span class="tile-meta" style="color:{c}">{m}</span></a>').format(
                h=href, t=title, i=icon, n=name, c=meta_color, m=meta)

def update_index(class_counts, miss_items_all):
    path = os.path.join(BASE, "index.html")
    html = open(path, encoding="utf-8").read()

    if "英雄定位（6大职业）" in html:
        print("index.html 已包含 08-11 板块，跳过首页更新")
        return

    # ---- 08 英雄职业 ----
    c_tiles = []
    for idx, (name, en, icon, color, desc, subs, core_stats, runes, items) in enumerate(CLASSES):
        c_tiles.append(tile("classes/{}.html".format(name), en, icon, name,
                            "{}位英雄".format(class_counts[idx]), color))
    sec8 = ('<h2 class="sec" style="margin-top:40px"><span class="no">08</span>英雄定位（6大职业）</h2>\n'
            '  <p class="sec-desc">战士/法师/刺客/射手/坦克/辅助六大职业独立成页：细分流派 + 核心属性 + 推荐符文（可点击）+ 代表装备 + 该职业全部英雄。</p>\n'
            '  <div class="champ-grid">{}</div>').format("".join(c_tiles))

    # ---- 09 野怪与史诗资源 ----
    m_tiles = []
    for (name, en, icon, color, tlabel, desc, details, stats, extra) in MONSTERS:
        m_tiles.append(tile("monsters/{}.html".format(name), en, icon, name, tlabel, color))
    sec9 = ('<h2 class="sec" style="margin-top:40px"><span class="no">09</span>野怪与史诗资源（16个）</h2>\n'
            '  <p class="sec-desc">中立资源全图鉴：男爵、远古巨龙、六种元素亚龙、龙魂、峡谷先锋、虚空巢虫、阿塔坎（2025新增）、双Buff与野区营地，含刷新时间与增益机制。</p>\n'
            '  <div class="champ-grid">{}</div>').format("".join(m_tiles))

    # ---- 10 游戏模式 ----
    o_tiles = []
    for (name, en, icon, color, tag, desc, details, extra) in MODES:
        o_tiles.append(tile("modes/{}.html".format(name), en, icon, name, tag, color))
    sec10 = ('<h2 class="sec" style="margin-top:40px"><span class="no">10</span>游戏模式（7种）</h2>\n'
             '  <p class="sec-desc">常驻与限时轮换模式全收录：召唤师峡谷、极地大乱斗、斗魂竞技场、无限火力、克隆大作战、终极魔典与云顶之弈。</p>\n'
             '  <div class="champ-grid">{}</div>').format("".join(o_tiles))

    # ---- 11 游戏基础机制 ----
    b_tiles = []
    for (name, en, icon, color, desc, details, stats, items) in BASICS:
        b_tiles.append(tile("basics/{}.html".format(name), en, icon, name, "核心规则", color))
    sec11 = ('<h2 class="sec" style="margin-top:40px"><span class="no">11</span>游戏基础机制（6项）</h2>\n'
             '  <p class="sec-desc">补齐游戏认知的基础拼图：防御塔与建筑、兵线、视野与守卫、经济与经验、地图结构、阶段与运营。</p>\n'
             '  <div class="champ-grid">{}</div>').format("".join(b_tiles))

    # ---- 插入板块，工具板块 08 → 12 ----
    old_head = '<h2 class="sec"><span class="no">08</span>项目工具脚本</h2>'
    new_head = ('{}\n\n  {}\n\n  {}\n\n  {}\n\n  '
                '<h2 class="sec"><span class="no">12</span>项目工具脚本</h2>').format(sec8, sec9, sec10, sec11)
    assert old_head in html, "未找到工具板块标题(08)"
    html = html.replace(old_head, new_head, 1)

    # ---- 统计栏扩展 ----
    old_stats = ('<div class="stat"><b>31</b><span>属性机制</span></div>\n'
                 '    <div class="stat"><b>15</b><span>地区阵营</span></div>\n  </div>')
    new_stats = ('<div class="stat"><b>31</b><span>属性机制</span></div>\n'
                 '    <div class="stat"><b>15</b><span>地区阵营</span></div>\n'
                 '    <div class="stat"><b>63</b><span>符文系统</span></div>\n'
                 '    <div class="stat"><b>51</b><span>游戏机制</span></div>\n  </div>')
    assert old_stats in html, "未找到统计栏"
    html = html.replace(old_stats, new_stats, 1)

    # ---- 工具表新增行 ----
    old_row = '<tr><td>generate_stats_regions.py</td><td>生成31个属性页+15个地区页并更新首页</td><td>stats/ + regions/ + index.html</td></tr>'
    new_rows = (old_row + '\n<tr><td>generate_summoners_runes.py</td><td>生成16个召唤师技能页+63个符文页并更新首页</td><td>summoners/ + runes/ + index.html</td></tr>\n'
                '<tr><td>generate_gameplay_pages.py</td><td>生成6职业+16野怪+7模式+6机制页并更新首页</td><td>classes/ + monsters/ + modes/ + basics/ + index.html</td></tr>')
    assert old_row in html, "未找到工具表行"
    html = html.replace(old_row, new_rows, 1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

# ============ 主流程 ============

if __name__ == "__main__":
    cf, class_counts, mi1 = gen_class_pages()
    mf = gen_monster_pages()
    of = gen_mode_pages()
    bf, mi2 = gen_basic_pages()
    update_index(class_counts, mi1 + mi2)
    print("classes/: {} pages, counts: {}".format(len(cf), dict(zip([c[0] for c in CLASSES], class_counts))))
    print("monsters/: {} pages".format(len(mf)))
    print("modes/: {} pages".format(len(of)))
    print("basics/: {} pages".format(len(bf)))
    if mi1 + mi2:
        print("WARNING missing items:", sorted(set(mi1 + mi2)))
    else:
        print("all item references OK")
