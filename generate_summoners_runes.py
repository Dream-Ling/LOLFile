# -*- coding: utf-8 -*-
"""
扩充 index.html：按英雄/装备独立详情页模式生成
  1. summoners/ 16个召唤师技能详情页（现行11 + ARAM专属2 + 已移除3+2? 见数据）
  2. runes/     63个符文详情页（5大系：17基石 + 45小符文 + 1符文碎片）
  3. 更新 index.html：新增 06召唤师技能 / 07符文系统 板块，工具板块顺延为 08
运行: py generate_summoners_runes.py
"""
import os
import re
import sys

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
            cmap[name] = {"file": f, "en": info["en"], "title": info.get("title", "")}
    return cmap

CMAP = build_champ_map()

def champ_tiles(names):
    tiles, missing = [], []
    for n in names:
        c = CMAP.get(n)
        if c:
            tiles.append(
                '<a class="tile" href="../champions/{f}" title="{t}"><img src="../assets/champion/{e}.png" '
                'onerror="this.outerHTML=\'<div class=\\\'fallback\\\'>{fb}</div>\'">'
                '<span class="t-name">{n}</span></a>'.format(
                    f=c["file"], t=c["title"], e=c["en"], fb=n[0], n=n))
        else:
            missing.append(n)
    return tiles, missing

def stat_tiles(names):
    tiles = []
    for n in names:
        if os.path.exists(os.path.join(BASE, "stats", n + ".html")):
            tiles.append('<a class="tile" href="../stats/{n}.html"><div class="fallback">📜</div>'
                         '<span class="t-name">{n}</span></a>'.format(n=n))
    return tiles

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

# ============ 数据：召唤师技能 ============
# (name, en, icon, color, cd, status, desc, details, users, stats)
SPELLS = [
 ("闪现", "Flash", "⚡", "#f1c40f", "300秒", "现行",
  "向指针方向瞬移一段短距离。英雄联盟使用率最高的召唤师技能，超过九成对局人手一个，是开团、逃生、调整站位与衔接技能的基础。",
  ["施法距离约400码，可穿越大部分薄墙", "被沉默、禁锢等控制限制时无法施放", "经典应用：蕾欧娜R闪开团、李青R闪回踢、薇恩闪现拉开距离", "极地大乱斗中冷却缩短"],
  ["阿狸", "卢锡安", "蕾欧娜"], []),
 ("点燃", "Ignite", "🔥", "#e74c3c", "180秒", "现行",
  "点燃一名敌方英雄，5秒内持续造成真实伤害并施加重伤（治疗与回复效果降低）。斩杀残血与克制高回复英雄的利器。",
  ["真实伤害随施放者等级成长", "附带重伤：目标受到的治疗效果大幅降低", "对线期压迫与收割残局的核心技能"],
  ["泰隆", "卡特琳娜", "劫"], ["真实伤害", "治疗削减（重伤）"]),
 ("治疗术", "Heal", "💚", "#2ecc71", "240秒", "现行",
  "为自己与附近一名友军英雄恢复生命值，并短暂提升移动速度。双人路的标配技能。",
  ["同时治疗自己与血量最低的附近友军", "治疗后获得短暂的移动速度加成", "短时间内受到多个治疗术时效果衰减", "应对点燃重伤需谨慎使用时机"],
  ["金克丝", "薇恩", "伊泽瑞尔"], ["生命回复"]),
 ("屏障", "Barrier", "🛡", "#3498db", "180秒", "现行",
  "立即为自己套上一层吸收伤害的护盾，持续2秒。无需目标、瞬发，是对抗爆发伤害的保命首选。",
  ["护盾量随英雄等级成长", "持续2秒，比治疗术更具即时性", "常被中单法师与射手用于应对刺客切入"],
  ["维迦", "崔丝塔娜", "卢锡安"], ["护盾"]),
 ("净化", "Cleanse", "✨", "#9b59b6", "210秒", "现行",
  "解除自身所有控制效果，并在短时间内获得额外韧性。无法解除压制、击飞与浮空。",
  ["可解除眩晕、禁锢、沉默、减速等绝大多数控制", "同时移除点燃、虚弱等召唤师技能减益", "对强开团阵容的关键反制手段，使用时机决定成败"],
  ["薇恩", "卡莎", "崔丝塔娜"], ["韧性"]),
 ("虚弱", "Exhaust", "🌫", "#7f8c8d", "210秒", "现行",
  "削弱一名敌方英雄：大幅降低其移动速度与造成的伤害，持续3秒。保护后排、克制刺客切入的神技。",
  ["显著降低目标造成的伤害（约35%）", "大幅降低目标移动速度", "对突进型刺客（劫、卡兹克）有奇效", "辅助位与中单对抗刺客的常备选择"],
  ["锤石", "布隆", "璐璐"], ["减速"]),
 ("传送", "Teleport", "🌀", "#00b4d8", "360秒", "现行",
  "引导数秒后，传送至友方防御塔、小兵或守卫处。支援、回线与分推战术的基石。",
  ["引导时间约3.5-4秒（版本有微调）", "引导期间受到控制会被打断，打断后技能进入冷却", "分推英雄41分带战术的核心", "后期传送绕后开团可改变战局"],
  ["慎", "奥恩", "塞恩"], ["移动速度"]),
 ("幽灵疾步", "Ghost", "👻", "#1abc9c", "210秒", "现行",
  "获得持续10秒的移动速度加成，且期间可无视单位体积穿越小兵。追击与风筝的持久战技能。",
  ["持续10秒，移速加成随时间提升", "期间无视单位碰撞，走位更从容", "适合依赖持续贴身或拉扯的英雄", "与疾跑鞋（狂战士胫甲）叠加效果更佳"],
  ["德莱厄斯", "辛吉德", "泰达米尔"], ["移动速度"]),
 ("惩戒", "Smite", "🔪", "#c0392b", "15秒", "现行",
  "对野怪造成大量真实伤害并回复少量状态，打野位专属。携带惩戒才能获得打野装备与野区增益。",
  ["对野怪造成随等级成长的真实伤害", "击杀大型野怪回复生命与法力", "打野装备升级后可对敌方英雄施放（附魔效果）", "打野位的身份凭证：无惩戒打野效率极低"],
  ["李青", "格雷福斯", "沃里克"], ["真实伤害"]),
 ("清晰术", "Clarity", "💧", "#5dade2", "240秒", "ARAM专属",
  "为自己与附近友军恢复法力值。极地大乱斗专属技能，高蓝耗法师的续航保障。",
  ["恢复自身与附近队友的法力值", "极地大乱斗（嚎哭深渊）专属", "适合法师阵容对线消耗消耗战"],
  ["卡尔萨斯", "维迦", "奥莉安娜"], ["法力回复"]),
 ("标记与冲刺", "Mark / Dash", "❄", "#a8d8ea", "60秒", "ARAM专属",
  "掷出一枚雪球标记敌方英雄或建筑，短时间内可再次施放冲刺至被标记目标身边。极地大乱斗的位移与开团核心。",
  ["命中后数秒内可二段施放冲刺", "可越过地形直取后排", "极地大乱斗（嚎哭深渊）专属", "无位移英雄的救命稻草"],
  ["艾尼维亚", "茂凯", "厄运小姐"], []),
 ("洞察", "Clairvoyance", "👁", "#7f8c8d", "60秒", "已移除",
  "照亮地图任意一片区域数秒，为全队提供视野。S6赛季（2015年末）移除，让位于饰品化的视野体系。",
  ["全图任意位置施放，无消耗", "曾是辅助标配的情报技能", "S6赛季随视野系统改版移除"],
  [], ["视野范围"]),
 ("重生", "Revive", "🕊", "#7f8c8d", "540秒", "已移除",
  "死亡期间使用，立即在泉水复活并获得短暂加速。S6赛季移除。",
  ["死亡后立即于泉水复活", "复活后短暂提升移动速度", "因拖慢节奏与复活甲定位重叠而移除"],
  [], ["复活"]),
 ("晋升", "Promote", "🚩", "#7f8c8d", "180秒", "已移除",
  "将己方一个攻城小兵升格为攻城大师，大幅提升其属性。S3赛季移除。",
  ["攻城大师获得巨额生命与攻击加成", "推塔战术技能，曾配合分推体系", "S3赛季移除"],
  [], []),
 ("卫戍部队", "Fortify", "🏰", "#7f8c8d", "300秒", "已移除",
  "使己方所有防御塔短时间免疫伤害并提升攻速。S3赛季移除。",
  ["防御塔免疫伤害并提升攻击速度", "守塔反打型技能", "因拖慢节奏于S3赛季移除"],
  [], []),
 ("战意激增", "Surge", "🔆", "#7f8c8d", "210秒", "已移除",
  "提升自身法术强度与攻击速度。S3赛季移除，定位与装备加成重叠。",
  ["短时间内提升法术强度与攻击速度", "S3赛季移除，效果并入装备体系"],
  [], []),
]

# ============ 数据：符文 ============
TREES = {
    "精密": {"en": "Precision", "emblem": "🎯", "color": "#cd912e",
             "desc": "强化普攻与持续作战。射手与战士的主系，围绕攻速、暴击、治疗与传说层数展开。"},
    "主宰": {"en": "Domination", "emblem": "🗡", "color": "#c0392b",
             "desc": "爆发伤害与猎杀。刺客与爆发型英雄的主系，提供穿甲、吸血、视野与终极技能强化。"},
    "巫术": {"en": "Sorcery", "emblem": "✨", "color": "#9b59b6",
             "desc": "技能强化与法术资源。法师的主系，提供法力、冷却、移速与成长属性。"},
    "坚决": {"en": "Resolve", "emblem": "🛡", "color": "#27ae60",
             "desc": "耐久与对线防御。坦克与上单的主系，提供双抗、回复、护盾与推塔能力。"},
    "启迪": {"en": "Inspiration", "emblem": "💡", "color": "#00b4d8",
             "desc": "工具与创造性玩法。提供召唤师技能强化、经济与功能型增益，适合游走与战术型英雄。"},
}

# (tree, slot, name, en, icon, desc, details, champs, stats)
RUNES = [
 # ---- 精密：基石 ----
 ("精密", "基石符文", "强攻", "Press the Attack", "⚔",
  "对同一英雄连续命中3次普攻后，造成额外自适应伤害，并使其进入易伤状态（受到的所有伤害提升）。",
  ["第3次普攻触发额外伤害，随等级成长", "易伤：目标受到的所有来源伤害提升约8%，持续6秒", "适合高攻速、快节奏的压制型英雄"],
  ["卢锡安", "霞", "崔丝塔娜"], []),
 ("精密", "基石符文", "致命节奏", "Lethal Tempo", "⚡",
  "攻击敌方英雄时叠加攻击速度，叠满层数后突破攻速上限。持续站桩对拼的核心基石。",
  ["每层提供攻击速度加成，最多6层", "满层后突破2.5次/秒的攻速上限", "重做后成为大核射手与部分战士的选择"],
  ["薇恩", "易大师", "图奇"], ["攻击速度"]),
 ("精密", "基石符文", "迅捷步法", "Fleet Footwork", "👟",
  "移动与攻击积累充能，充满后下次普攻回复生命值并提供移动速度。对线续航型基石。",
  ["充能随移动距离与攻击积累", "回复量随等级成长，并提供短暂移速", "劣势对局与消耗对线的首选"],
  ["薇恩", "亚索", "金克丝"], []),
 ("精密", "基石符文", "征服者", "Conqueror", "🔥",
  "攻击或技能命中敌方英雄时叠加自适应之力，叠满层数后将造成的部分伤害转化为治疗。",
  ["最多12层，近战英雄叠层速度更快", "满层后伤害转化治疗，持续作战质变", "战士内战与前排对拼的绝对主流"],
  ["阿特罗克斯", "锐雯", "菲奥娜"], ["生命偷取"]),
 # ---- 精密：第1排 ----
 ("精密", "第1排 · 三选一", "过度治疗", "Overheal", "❤",
  "你受到的溢出治疗转化为护盾，护盾上限基于最大生命值。",
  ["吸血与治疗溢出的部分自动转化为护盾", "上限随等级与最大生命值成长", "与破败、饮血剑等吸血装配合良好"],
  ["德莱文", "厄运小姐"], ["护盾"]),
 ("精密", "第1排 · 三选一", "凯旋", "Triumph", "🏆",
  "参与击杀敌方英雄后，回复12%已损失生命值并获得额外金币。",
  ["击杀回复12%已损失生命值", "额外获得25金币，滚雪球利器", "团战多杀时的救命符文"],
  ["卡特琳娜", "德莱厄斯", "阿卡丽"], ["金币获取"]),
 ("精密", "第1排 · 三选一", "气定神闲", "Presence of Mind", "🧘",
  "对敌方英雄造成伤害时恢复法力或能量，参与击杀后额外回复大量资源。",
  ["命中英雄持续回复法力/能量", "击杀与助攻回复最大法力的一定比例", "高耗蓝英雄的循环保障"],
  ["瑞兹", "奥莉安娜", "卡萨丁"], ["法力值"]),
 # ---- 精密：第2排 ----
 ("精密", "第2排 · 三选一", "传说：欢欣", "Legend: Alacrity", "🌬",
  "击杀小兵、野怪与英雄收集传说层数，每层提供攻击速度。",
  ["层数通过补刀、打野与击杀积累", "满层后获得可观的攻速加成", "传说系列（欢欣/血脉/急速）共用叠层机制"],
  ["崔丝塔娜", "金克丝", "希维尔"], ["攻击速度"]),
 ("精密", "第2排 · 三选一", "传说：血脉", "Legend: Bloodline", "🩸",
  "传说层数提供生命偷取，满层后吸血能力显著提升。",
  ["每层提供生命偷取", "满层获得额外吸血加成", "搭配吸血装备形成质变"],
  ["德莱文", "薇恩", "图奇"], ["生命偷取"]),
 ("精密", "第2排 · 三选一", "传说：急速", "Legend: Haste", "🌀",
  "传说层数提供技能急速（S14赛季新增）。",
  ["每层提供技能急速", "适合依赖技能循环的英雄", "与传说系列共用叠层机制"],
  ["杰斯", "艾瑞莉娅", "锐雯"], ["技能急速"]),
 # ---- 精密：第3排 ----
 ("精密", "第3排 · 三选一", "坚毅不倒", "Last Stand", "📈",
  "生命值越低，造成的伤害越高。",
  ["生命值低于60%开始生效，越低加成越高", "残血反杀类英雄的灵魂符文", "配合吸血与护盾英雄收益最大"],
  ["奥拉夫", "锐雯", "弗拉基米尔"], []),
 ("精密", "第3排 · 三选一", "砍倒", "Cut Down", "🪓",
  "对最大生命值高于自己的敌方英雄造成额外伤害。",
  ["目标生命值优势越大，增伤越高", "打坦克阵容的核心符文", "多前排阵容对局优先选择"],
  ["克格莫", "希维尔", "克格莫"], []),
 ("精密", "第3排 · 三选一", "致命一击", "Coup de Grace", "💀",
  "对生命值低于40%的敌方英雄造成额外伤害，参与击杀后短暂获得自适应之力。",
  ["斩杀线补强：残血目标增伤", "参与击杀后获得自适应之力加成", "收割型英雄的收尾神器"],
  ["卢锡安", "卡特琳娜", "派克"], []),
 # ---- 主宰：基石 ----
 ("主宰", "基石符文", "电刑", "Electrocute", "⚡",
  "短时间内用3次独立的攻击或技能命中同一英雄后，造成一段额外自适应伤害。",
  ["触发窗口约3秒，冷却20秒", "连招型刺客的爆发补强", "一套技能触发的节奏标尺"],
  ["劫", "阿卡丽", "卡特琳娜"], []),
 ("主宰", "基石符文", "掠食者", "Predator", "🐺",
  "为鞋子附加主动效果：脱战引导后获得爆发性移动速度，下次攻击或技能造成额外自适应伤害。",
  ["脱战后引导约1.5秒激活", "冷却较长，适合游走抓人节奏", "打野与中单的突袭发起器"],
  ["沃里克", "赫卡里姆", "雷恩加尔"], ["移动速度"]),
 ("主宰", "基石符文", "黑暗收割", "Dark Harvest", "🌑",
  "对生命值低于一半的敌方英雄造成额外自适应伤害，每次触发后永久提升其伤害。",
  ["对残血英雄的处决型基石", "每次触发永久提升伤害，后期滚雪球", "大乱斗与后期阵容的宠儿"],
  ["卡尔萨斯", "卡莎", "辛德拉"], []),
 ("主宰", "基石符文", "丛刃", "Hail of Blades", "🗡",
  "普攻命中英雄后，前3次攻击获得极 高攻击速度加成。",
  ["脱离战斗后重置", "短冷却，爆发起手利器", "配合第一下普攻特效（如破败、魔宗）收益极高"],
  ["德莱文", "卡莎", "莎弥拉"], ["攻击速度"]),
 # ---- 主宰：第1排 ----
 ("主宰", "第1排 · 三选一", "恶意中伤", "Cheap Shot", "🎯",
  "对行动受损（减速、定身、沉默等）的敌方英雄造成额外真实伤害。",
  ["对被控制目标造成真实伤害", "同一目标有内置冷却", "与减速、定身效果天然联动"],
  ["锤石", "蕾欧娜", "布隆"], ["真实伤害"]),
 ("主宰", "第1排 · 三选一", "血之滋味", "Taste of Blood", "🩸",
  "伤害敌方英雄时回复生命值（每个目标有冷却）。",
  ["命中英雄即回血，冷却约20秒", "对线消耗战的隐形血包", "刺客与战士的续航补足"],
  ["泰隆", "阿卡丽"], []),
 ("主宰", "第1排 · 三选一", "猛然冲击", "Sudden Impact", "💫",
  "使用位移技能或潜行后，短时间内获得穿甲与法术穿透。",
  ["位移/潜行后触发，持续数秒", "穿甲与法穿随等级成长", "切入型刺客的标配"],
  ["劫", "卡兹克", "伊芙琳"], ["穿甲", "法术穿透"]),
 # ---- 主宰：第2排（S14改版）----
 ("主宰", "第2排 · 三选一", "可怕纪念品", "Grisly Mementos", "🧿",
  "击杀敌方英雄、守卫与野怪时收集纪念品，积攒后获得自适应之力（S14新增，替代眼球收集器）。",
  ["战利品收集型符文，滚雪球成长", "参与击杀与排眼均可积累", "主宰系成长属性的主要来源"],
  ["派克", "雷恩加尔", "李青"], []),
 ("主宰", "第2排 · 三选一", "深度守卫", "Deep Ward", "👁",
  "你在敌方半区放置的守卫持续时间大幅延长（S14新增，替代僵尸守卫）。",
  ["敌方半区守卫延长时间", "野区入侵与视野压制的支撑", "打野与游走辅助的视野工具"],
  ["李青", "巴德", "锤石"], ["视野范围"]),
 ("主宰", "第2排 · 三选一", "第六感", "Sixth Sense", "🔮",
  "当你被敌方守卫侦测到时，获得短暂的移动速度加成（S14新增，替代幽灵魄罗）。",
  ["被视野侦测时提供提示性加速", "判断自己是否暴露的关键情报", "反野与绕后开团的博弈工具"],
  ["伊芙琳", "李青", "泰隆"], ["移动速度"]),
 # ---- 主宰：第3排 ----
 ("主宰", "第3排 · 三选一", "寻宝猎人", "Treasure Hunter", "💰",
  "首次参与击杀每位敌方英雄时获得额外金币（最多5层）。",
  ["每击杀过一名敌方英雄各叠一层", "经济滚雪球符文", "刺客与打野的滚雪球首选"],
  ["派克", "德莱文", "塔莉垭"], ["金币获取"]),
 ("主宰", "第3排 · 三选一", "无情猎手", "Relentless Hunter", "🏃",
  "参与击杀每位敌方英雄获得额外脱战移动速度（最多5层）。",
  ["脱战移速叠加，最多5层", "游走支援与转线的速度保障"],
  ["泰隆", "派克", "赫卡里姆"], ["移动速度"]),
 ("主宰", "第3排 · 三选一", "终极猎人", "Ultimate Hunter", "🌀",
  "参与击杀每位敌方英雄获得终极技能急速（最多5层）。",
  ["终极技能急速叠加，最多5层", "大招依赖型英雄的循环核心"],
  ["艾克", "慎", "佐伊"], ["技能急速"]),
 # ---- 巫术：基石 ----
 ("巫术", "基石符文", "召唤艾黎", "Summon Aery", "🌬",
  "攻击敌人时造成额外伤害，强化友军时提供护盾。艾黎需返回身边后才能再次出发。",
  ["伤害与护盾双模式，攻辅两用", "冷却极短，持续消耗能力强", "增益型辅助与消耗型法师的主流基石"],
  ["璐璐", "拉克丝", "娑娜"], ["护盾"]),
 ("巫术", "基石符文", "奥术彗星", "Arcane Comet", "☄",
  "技能命中敌方英雄后，召唤一颗彗星在其位置造成范围伤害。彗星未命中则缩短冷却。",
  ["命中触发彗星坠落，有短暂延迟", "未命中时冷却大幅缩短", "远程消耗型法师的压制力来源"],
  ["泽拉斯", "维克托", "拉克丝"], []),
 ("巫术", "基石符文", "相位猛冲", "Phase Rush", "💨",
  "短时间内用3次攻击或技能命中同一英雄后，获得爆发性移动速度与韧性。",
  ["3次命中后触发，持续数秒", "移速+韧性双重加成", "近战法师拉扯与中短距离缠斗的引擎"],
  ["瑞兹", "弗拉基米尔", "卡萨丁"], ["移动速度"]),
 # ---- 巫术：第1排 ----
 ("巫术", "第1排 · 三选一", "无效化之法球", "Nullifying Orb", "🔵",
  "生命值较低时获得一个吸收魔法伤害的护盾（冷却60秒）。",
  ["低血量自动触发魔法护盾", "对抗AP阵容的保命符文", "与生命值无关，专注魔法伤害"],
  ["希维尔", "卡西奥佩娅", "瑞兹"], ["魔法抗性"]),
 ("巫术", "第1排 · 三选一", "法力流系带", "Manaflow Band", "💙",
  "技能命中敌方英雄时提升法力上限，叠满层数后开始持续回复法力。",
  ["命中英雄叠层提升法力上限", "满层后每秒回复法力", "高耗蓝法师的蓝量解决方案"],
  ["奥莉安娜", "泽拉斯", "阿狸"], ["法力值", "法力回复"]),
 ("巫术", "第1排 · 三选一", "灵光披风", "Nimbus Cloak", "🌪",
  "施放召唤师技能后获得爆发性移动速度并无视单位碰撞。",
  ["闪现、点燃等任意召唤师技能触发", "持续数秒的移速与穿越单位", "开团与逃生的隐形引擎"],
  ["加里奥", "慎", "赫卡里姆"], ["移动速度"]),
 # ---- 巫术：第2排 ----
 ("巫术", "第2排 · 三选一", "超然", "Transcendence", "⏳",
  "达到指定等级时获得技能急速，参与击杀英雄后缩短基础技能冷却。",
  ["等级成长型技能急速", "击杀参与后返还基础技能冷却", "技能循环型英雄的核心小符文"],
  ["奥莉安娜", "辛德拉", "阿狸"], ["技能急速"]),
 ("巫术", "第2排 · 三选一", "迅捷", "Celerity", "👟",
  "获得移动速度加成，并将额外移动速度的一部分转化为自适应之力。",
  ["常驻移速加成", "额外移速转化为自适应之力", "高机动英雄的双重收益"],
  ["赫卡里姆", "塔莉垭", "希维尔"], ["移动速度"]),
 ("巫术", "第2排 · 三选一", "绝对专注", "Absolute Focus", "🎯",
  "生命值高于70%时获得自适应之力。",
  ["保持高血线时的属性压制", "远程消耗与站桩法师的偏好", "与护盾、回复体系配合保持触发"],
  ["泽拉斯", "佐伊", "凯特琳"], []),
 # ---- 巫术：第3排 ----
 ("巫术", "第3排 · 三选一", "焦灼", "Scorch", "🔥",
  "技能命中敌方英雄时造成额外魔法伤害（冷却10秒）。",
  ["前期对线的消耗利器", "冷却短、频率高", "压制线权与血线的关键"],
  ["卢锡安", "泽拉斯", "提莫"], []),
 ("巫术", "第3排 · 三选一", "水上行走", "Waterwalking", "🌊",
  "在河道中获得移动速度与自适应之力加成。",
  ["河道专属移速与属性加成", "游走支援与河道争夺增强", "打野与中单的河道博弈符文"],
  ["格雷福斯", "李青", "塔莉垭"], ["移动速度"]),
 ("巫术", "第3排 · 三选一", "风暴聚集", "Gathering Storm", "⛈",
  "随游戏时间推移，周期性获得不断成长的自适应之力。",
  ["每隔几分钟获得一层永久自适应之力", "后期大核英雄的标配", "翻盘与后期阵容的保障"],
  ["凯尔", "希维尔", "卡莎"], []),
 # ---- 坚决：基石 ----
 ("坚决", "基石符文", "不灭之握", "Grasp of the Undying", "✊",
  "每隔数秒，下次对英雄的普攻造成基于自身最大生命值的魔法伤害、回复生命并永久提升生命值。",
  ["伤害与回复基于最大生命值", "每次触发永久+5生命值，无限成长", "坦克上单对线的万金油基石"],
  ["塞恩", "慎", "奥恩"], ["生命值"]),
 ("坚决", "基石符文", "余震", "Aftershock", "🌋",
  "定身敌方英雄后获得双抗加成，短暂延迟后对周围敌人造成伤害。",
  ["定身（眩晕、禁锢等）触发", "先获得双抗，延迟后造成范围伤害", "开团坦克的承伤与补伤核心"],
  ["蕾欧娜", "瑟庄妮", "诺提勒斯"], ["护甲", "魔法抗性"]),
 ("坚决", "基石符文", "守护者", "Guardian", "🤝",
  "守护一名附近友军：其受到伤害时，为其提供护盾与移动速度。",
  ["自动守护最近的友军", "触发时提供护盾与移速", "保护型辅助的专属基石"],
  ["塔里克", "布隆", "璐璐"], ["护盾"]),
 # ---- 坚决：第1排 ----
 ("坚决", "第1排 · 三选一", "护盾猛击", "Shield Bash", "💪",
  "获得护盾时提升双抗，下次普攻造成额外自适应伤害。",
  ["护盾期间双抗提升", "下次普攻附带额外伤害", "护盾系英雄（锐雯、芮尔）的对拼强化"],
  ["锐雯", "芮尔", "卡蜜尔"], ["护盾"]),
 ("坚决", "第1排 · 三选一", "爆破", "Demolish", "🧱",
  "靠近敌方防御塔时蓄力，下次普攻对该塔造成基于最大生命值的巨额伤害。",
  ["伤害基于自身最大生命值", "冷却约45秒", "坦克与辅助的推塔经济来源"],
  ["塞恩", "奥恩", "波比"], []),
 ("坚决", "第1排 · 三选一", "生命源泉", "Font of Life", "💧",
  "对敌方英雄施加控制效果后标记目标，友军攻击被标记目标时获得治疗。",
  ["控制命中即标记", "队友攻击标记目标回血", "控制型辅助的团队续航"],
  ["锤石", "布隆", "塔里克"], []),
 # ---- 坚决：第2排 ----
 ("坚决", "第2排 · 三选一", "骸骨镀层", "Bone Plating", "🦴",
  "受到敌方英雄伤害后，接下来3次来自英雄的伤害降低（冷却45秒）。",
  ["抵挡3次英雄伤害的减伤护膜", "对拼与被突袭时的关键减伤", "被打破后有较长冷却"],
  ["德莱厄斯", "塞恩", "蕾欧娜"], []),
 ("坚决", "第2排 · 三选一", "复苏之风", "Second Wind", "🍃",
  "受到敌方英雄伤害后，持续回复已损失生命值。",
  ["按已损失生命值比例回复", "对消耗型对线尤其有效", "劣势局的隐形续航"],
  ["慎", "蒙多医生", "弗拉基米尔"], ["生命回复"]),
 ("坚决", "第2排 · 三选一", "调节", "Conditioning", "⚖",
  "12分钟后获得双抗加成，并使总双抗提升一定比例。",
  ["12分钟固定触发", "提供双抗并按比例放大总抗性", "中后期坦克的属性拐点"],
  ["奥恩", "塞恩", "加里奥"], ["护甲", "魔法抗性"]),
 # ---- 坚决：第3排 ----
 ("坚决", "第3排 · 三选一", "过度生长", "Overgrowth", "🌳",
  "附近小兵死亡时叠加生命值，叠满层数后获得额外百分比生命值加成。",
  ["补刀环境自动叠层", "满层获得额外生命值加成", "纯坦度成长型符文"],
  ["塞恩", "茂凯", "奥恩"], ["生命值"]),
 ("坚决", "第3排 · 三选一", "复苏", "Revitalize", "💚",
  "提升治疗与护盾强度，对低生命值目标的效果更佳。",
  ["治疗与护盾全效果提升", "目标低血量时增益更强", "治疗辅助与吸血英雄的双倍收益"],
  ["索拉卡", "娑娜", "璐璐"], []),
 ("坚决", "第3排 · 三选一", "坚定", "Unflinching", "🏔",
  "获得韧性与减速抗性，施放召唤师技能后短暂提升。",
  ["常驻韧性与减速抗性", "施放召唤师技能后额外提升", "先手开团坦克的进场保障"],
  ["诺提勒斯", "赫卡里姆", "加里奥"], ["韧性"]),
 # ---- 启迪：基石 ----
 ("启迪", "基石符文", "冰川增幅", "Glacial Augment", "❄",
  "定身敌方英雄后，在其周围生成持续存在的减速冰川射线。",
  ["控制命中生成大范围减速区域", "限制走位与分割战场", "功能型辅助与控制法师的团战引擎"],
  ["巴德", "艾希", "莫甘娜"], ["减速"]),
 ("启迪", "基石符文", "启封的秘籍", "Unsealed Spellbook", "📖",
  "每隔一段时间可以将一个召唤师技能替换为新的召唤师技能，使用越频繁替换越快。",
  ["定期更换召唤师技能", "按局势切换传送/点燃/净化", "战术灵活性的上限符文"],
  ["慎", "瑞兹", "杰斯"], []),
 ("启迪", "基石符文", "先攻", "First Strike", "🥇",
  "脱战状态下率先对敌方英雄造成伤害时，造成额外真实伤害并获得金币。",
  ["先手命中触发额外伤害", "造成伤害的一部分转化为金币", "长手消耗英雄的隐形经济"],
  ["杰斯", "提莫", "妮蔻"], ["金币获取"]),
 # ---- 启迪：第1排 ----
 ("启迪", "第1排 · 三选一", "海克斯闪现传送带", "Hextech Flashtraption", "🔩",
  "闪现处于冷却期间，可施放一个引导式的海克斯闪现（施法距离较短）。",
  ["闪现CD期间可用，引导约1秒", "距离短于普通闪现", "游走辅助的机动补足"],
  ["派克", "巴德", "锤石"], []),
 ("启迪", "第1排 · 三选一", "神奇之鞋", "Magical Footwear", "👞",
  "12分钟时免费获得一双已升级的鞋子，参与击杀可提前获得，鞋子提供少量额外移速。",
  ["12分钟免费升级鞋", "每次参与击杀提前45秒", "省下300金币的经济符文"],
  ["维克托", "阿狸", "杰斯"], ["移动速度"]),
 ("启迪", "第1排 · 三选一", "完美计时", "Perfect Timing", "⏱",
  "12分钟时获得一个免费秒表，可合成中娅沙漏、石像鬼石板甲等装备。",
  ["12分钟免费秒表", "合成装备时可抵扣部分费用", "对抗爆发阵容的保险单"],
  ["阿卡丽", "艾克", "维迦"], []),
 # ---- 启迪：第2排 ----
 ("启迪", "第2排 · 三选一", "饼干配送", "Biscuit Delivery", "🍪",
  "每2分钟获得一块饼干（共6块），食用恢复生命与法力并永久提升最大法力值。",
  ["2/4/6/8/10/12分钟各一块", "回复生命与法力", "永久提升最大法力值"],
  ["拉克丝", "奥莉安娜", "阿狸"], ["法力值"]),
 ("启迪", "第2排 · 三选一", "小兵去质器", "Minion Dematerializer", "🧨",
  "获得6个去质器，使用后立即击杀一名小兵，并永久提升对该类型小兵的伤害。",
  ["开局即获得6个", "立即处决小兵（清线/控线工具）", "永久增伤该类型小兵"],
  ["莫甘娜", "奥莉安娜", "维克托"], []),
 ("启迪", "第2排 · 三选一", "星界洞悉", "Cosmic Insight", "🌌",
  "获得召唤师技能急速与装备主动效果急速。",
  ["召唤师技能急速+装备急速双重加成", "闪现与主动装备更快转好", "通用型万金油符文"],
  ["卢锡安", "锤石", "阿狸"], ["召唤师技能急速"]),
 # ---- 启迪：第3排 ----
 ("启迪", "第3排 · 三选一", "未来市场", "Future's Market", "🏦",
  "可以透支金币购买装备，欠款需支付少量手续费。",
  ["提前拿到关键装备的时间差优势", "透支需支付手续费", "装备成型节奏的杠杆"],
  ["德莱文", "莎弥拉", "杰斯"], ["金币获取"]),
 ("启迪", "第3排 · 三选一", "三重补药", "Triple Tonic", "🧪",
  "在特定时间点获得三瓶强化药剂，分别提供强力增益（S14新增，替代时间扭曲补药）。",
  ["固定时间点发放三瓶药剂", "分别强化输出、坦度与技能", "关键节点的战力爆发"],
  ["佐伊", "杰斯", "妮蔻"], []),
 ("启迪", "第3排 · 三选一", "行进速率", "Approach Velocity", "🚀",
  "朝附近移动受损的敌方英雄移动时，获得额外移动速度。",
  ["追击被减速/定身目标时加速", "与冰川增幅、控制技能联动", "追击型辅助与射手的粘人引擎"],
  ["锤石", "艾希", "莫甘娜"], ["减速"]),
 # ---- 符文碎片（独立页）----
 ("符文碎片", "属性碎片", "符文碎片", "Runes Shards", "🔹",
  "基石与小符文之外的三个属性槽位：进攻、灵活、防御各选一，用于补足英雄最缺的属性。",
  ["进攻槽：自适应之力 / 攻击速度 / 技能急速", "灵活槽：自适应之力 / 移动速度 / 生命值", "防御槽：生命值 / 韧性与减速抗性 / 生命回复", "自适应之力会根据英雄基础属性自动转化为攻击力或法术强度"],
  [], []),
]

# ============ 生成：召唤师技能页 ============

def gen_spell_pages():
    sdir = os.path.join(BASE, "summoners")
    os.makedirs(sdir, exist_ok=True)
    files = [s[0] + ".html" for s in SPELLS]
    missing_all = []
    for i, (name, en, icon, color, cd, status, desc, details, users, stats) in enumerate(SPELLS):
        prev_l = '<a href="{}">← {}</a>'.format(files[i-1], SPELLS[i-1][0]) if i > 0 else ""
        next_l = '<a href="{}">{} →</a>'.format(files[i+1], SPELLS[i+1][0]) if i < len(SPELLS)-1 else ""
        st_color = {"现行": "#c8aa6e", "ARAM专属": "#00b4d8", "已移除": "#7f8c8d"}.get(status, "#c8aa6e")
        badges = ('<span class="badge" style="border-color:{sc};color:{sc}">{st}</span>'
                  '<span class="badge">⏱ 冷却 {cd}</span>'
                  '<span class="badge">英雄联盟召唤师技能</span>').format(sc=st_color, st=status, cd=cd)
        sections = [("技能说明", '<div class="desc-line">{}</div>'.format(desc))]
        if details:
            sections.append(("机制细节", "<ul class='detail'>{}</ul>".format(
                "".join("<li>{}</li>".format(d) for d in details))))
        if users:
            tiles, miss = champ_tiles(users)
            missing_all += miss
            if tiles:
                sections.append(("典型使用者", '<div class="grid-tiles champs">{}</div>'.format("".join(tiles))))
        if stats:
            tiles = stat_tiles(stats)
            if tiles:
                sections.append(("相关属性机制", '<div class="grid-tiles">{}</div>'.format("".join(tiles))))
        render_page(os.path.join(sdir, files[i]),
                    "{} | 英雄联盟召唤师技能详解".format(name),
                    top_nav(prev_l, next_l), icon, color, name, en, badges, sections,
                    "英雄联盟资料库 · 召唤师技能详解 · 数值随版本调整，以游戏内为准")
    return files, missing_all

# ============ 生成：符文页 ============

def gen_rune_pages():
    rdir = os.path.join(BASE, "runes")
    os.makedirs(rdir, exist_ok=True)
    files = [r[2] + ".html" for r in RUNES]
    missing_all = []
    for i, (tree, slot, name, en, icon, desc, details, champs, stats) in enumerate(RUNES):
        prev_l = '<a href="{}">← {}</a>'.format(files[i-1], RUNES[i-1][2]) if i > 0 else ""
        next_l = '<a href="{}">{} →</a>'.format(files[i+1], RUNES[i+1][2]) if i < len(RUNES)-1 else ""
        if tree == "符文碎片":
            color, temblem = "#a09b8c", "🔹"
            tree_badge = '<span class="badge" style="border-color:#a09b8c;color:#a09b8c">🔹 属性碎片</span>'
        else:
            t = TREES[tree]
            color, temblem = t["color"], t["emblem"]
            tree_badge = ('<span class="badge" style="border-color:{c};color:{c}">{e} {t}系</span>'
                          '<span class="badge">{s}</span>').format(c=t["color"], e=t["emblem"], t=tree, s=slot)
        badges = tree_badge + '<span class="badge">英雄联盟符文系统</span>'
        sections = [("符文说明", '<div class="desc-line">{}</div>'.format(desc))]
        if tree != "符文碎片" and tree in TREES:
            sections.append(("所属系别", '<div class="desc-line"><b>{e} {t}（{en}）</b>：{d}</div>'.format(
                e=TREES[tree]["emblem"], t=tree, en=TREES[tree]["en"], d=TREES[tree]["desc"])))
        if details:
            sections.append(("机制细节", "<ul class='detail'>{}</ul>".format(
                "".join("<li>{}</li>".format(d) for d in details))))
        if champs:
            tiles, miss = champ_tiles(champs)
            missing_all += miss
            if tiles:
                sections.append(("代表英雄", '<div class="grid-tiles champs">{}</div>'.format("".join(tiles))))
        if stats:
            tiles = stat_tiles(stats)
            if tiles:
                sections.append(("相关属性机制", '<div class="grid-tiles">{}</div>'.format("".join(tiles))))
        title = "{} | {}符文详解".format(name, tree if tree != "符文碎片" else "符文碎片")
        render_page(os.path.join(rdir, files[i]), title,
                    top_nav(prev_l, next_l), icon, color, name, en, badges, sections,
                    "英雄联盟资料库 · 符文系统详解 · 数值随版本调整，以游戏内为准")
    return files, missing_all

# ============ 更新 index.html ============

def update_index(spell_files, rune_files):
    path = os.path.join(BASE, "index.html")
    html = open(path, encoding="utf-8").read()

    # ---- 召唤师技能板块 tiles ----
    st_map = {"现行": "#c8aa6e", "ARAM专属": "#00b4d8", "已移除": "#7f8c8d"}
    s_tiles = []
    for (name, en, icon, color, cd, status, desc, details, users, stats) in SPELLS:
        meta = cd if status == "现行" else status
        s_tiles.append('<a class="champ-tile" href="summoners/{f}" title="{en}" style="padding:14px 6px 12px">'
                       '<span style="font-size:1.6em;margin-bottom:6px">{i}</span><span class="tile-name">{n}</span>'
                       '<span class="tile-meta" style="color:{c}">{m}</span></a>'.format(
                           f=name + ".html", en=en, i=icon, n=name, c=st_map[status], m=meta))
    sec6 = ('<h2 class="sec" style="margin-top:40px"><span class="no">06</span>召唤师技能（16项）</h2>\n'
            '  <p class="sec-desc">每个召唤师技能独立成页：机制说明 + 使用场景 + 典型使用者（可点击进入英雄详情），含ARAM专属与历史移除技能。</p>\n'
            '  <div class="champ-grid">{}</div>').format("".join(s_tiles))

    # ---- 符文板块 tiles ----
    tree_color = {t: TREES[t]["color"] for t in TREES}
    tree_color["符文碎片"] = "#a09b8c"
    r_tiles = []
    for (tree, slot, name, en, icon, desc, details, champs, stats) in RUNES:
        short_slot = "基石" if "基石" in slot else ("碎片" if tree == "符文碎片" else "小符文")
        r_tiles.append('<a class="champ-tile" href="runes/{f}" title="{en}" style="padding:14px 6px 12px">'
                       '<span style="font-size:1.6em;margin-bottom:6px">{i}</span><span class="tile-name">{n}</span>'
                       '<span class="tile-meta" style="color:{c}">{t}·{s}</span></a>'.format(
                           f=name + ".html", en=en, i=icon, n=name, c=tree_color[tree], t=tree, s=short_slot))
    sec7 = ('<h2 class="sec" style="margin-top:40px"><span class="no">07</span>符文系统（63枚）</h2>\n'
            '  <p class="sec-desc">现行五大符文系（S14-S15）：精密/主宰/巫术/坚决/启迪，17枚基石 + 45枚小符文 + 符文碎片，每枚独立成页并附代表英雄。</p>\n'
            '  <div class="champ-grid">{}</div>').format("".join(r_tiles))

    old_head = '<h2 class="sec"><span class="no">06</span>项目工具脚本</h2>'
    new_head = ('{}\n\n  {}\n\n  <h2 class="sec"><span class="no">08</span>项目工具脚本</h2>'
                ).format(sec6, sec7)
    assert old_head in html, "未找到工具板块标题，index.html 结构可能已变化"
    html = html.replace(old_head, new_head, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

# ============ 主流程 ============

if __name__ == "__main__":
    sf, m1 = gen_spell_pages()
    rf, m2 = gen_rune_pages()
    update_index(sf, rf)
    print("summoners/: {} pages".format(len(sf)))
    print("runes/: {} pages".format(len(rf)))
    if m1 or m2:
        print("WARNING missing champions:", sorted(set(m1 + m2)))
    else:
        print("all champion references OK")
