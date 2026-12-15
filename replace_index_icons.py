# -*- coding: utf-8 -*-
"""
将 index.html 中的 emoji 图标替换为游戏官方图标:
  下载: 召唤师技能/符文(ddragon) + 职业/野怪/模式(CommunityDragon)
  复用: assets/champion(地区=代表英雄头像) + assets/item(属性/基础机制)
按 href 精准替换, 图标不可用时保留原 emoji。
"""
import os
import re
import ssl
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.join(BASE, "index.html")
CD = "https://raw.communitydragon.org/latest/"
DDIMG = "https://ddragon.leagueoflegends.com/cdn/img/"
DDVER = "https://ddragon.leagueoflegends.com/cdn/16.17.1/img/"

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, context=ctx, timeout=timeout).read()

def ls(url):
    try:
        txt = fetch(url).decode('utf-8', 'replace')
        return [l for l in re.findall(r'href="([^"]+)"', txt) if not l.startswith(('/', 'http', '?', '#'))]
    except Exception:
        return []

def valid_img(b):
    return (b[:8] == b'\x89PNG\r\n\x1a\n' or b[:3] == b'\xff\xd8\xff' or
            b[:5] == b'<?xml' or b[:4] == b'<svg')

# ============ 1. 下载任务 (url -> 本地相对路径) ============
DL = {}
def add(url, rel):
    DL[url] = rel.replace('/', os.sep)

# --- 召唤师技能 (ddragon, 已移除技能用Jade翡翠版图标) ---
SUMMONERS = {
    '闪现': 'SummonerFlash', '点燃': 'SummonerDot', '治疗术': 'SummonerHeal',
    '屏障': 'SummonerBarrier', '净化': 'SummonerBoost', '虚弱': 'SummonerExhaust',
    '传送': 'SummonerTeleport', '幽灵疾步': 'SummonerHaste', '惩戒': 'SummonerSmite',
    '清晰术': 'SummonerMana', '标记与冲刺': 'SummonerSnowball',
    '洞察': 'SummonerClairvoyance_Jade', '重生': 'SummonerRevive_Jade',
    '晋升': 'SummonerSpell_Promote_Jade', '卫戍部队': 'SummonerFortify_Jade',
    '战意激增': 'SummonerBattleCry_Jade',
}
for name, key in SUMMONERS.items():
    add(DDVER + 'spell/%s.png' % key, 'assets/spell/%s.png' % key)

# --- 符文 (ddragon runesReforged) ---
RUNE_INDEX_NAMES = [
    '强攻', '致命节奏', '迅捷步法', '征服者', '过度治疗', '凯旋', '气定神闲', '传说：欢欣',
    '传说：血脉', '传说：急速', '坚毅不倒', '砍倒', '致命一击', '电刑', '掠食者', '黑暗收割',
    '丛刃', '恶意中伤', '血之滋味', '猛然冲击', '可怕纪念品', '深度守卫', '第六感', '寻宝猎人',
    '无情猎手', '终极猎人', '召唤艾黎', '奥术彗星', '相位猛冲', '无效化之法球', '法力流系带',
    '灵光披风', '超然', '迅捷', '绝对专注', '焦灼', '水上行走', '风暴聚集', '不灭之握', '余震',
    '守护者', '护盾猛击', '爆破', '生命源泉', '骸骨镀层', '复苏之风', '调节', '过度生长',
    '复苏', '坚定', '冰川增幅', '启封的秘籍', '先攻', '海克斯闪现传送带', '神奇之鞋',
    '完美计时', '饼干配送', '小兵去质器', '星界洞悉', '未来市场', '三重补药', '行进速率', '符文碎片',
]
# 首页旧译名 -> 16.17.1实际名称
RUNE_ALIAS = {
    '过度治疗': '吸收生命力', '传说：血脉': '传说：血统', '可怕纪念品': '可怖纪念品',
    '深度守卫': '深入守卫', '召唤艾黎': '召唤：艾黎', '相位猛冲': '风暴掠袭者的狂涌',
    '海克斯闪现传送带': '海克斯科技闪现罗网', '未来市场': '返现', '行进速率': '行近速率',
}
# 已移除符文: 尝试旧图标路径(ddragon无版本 + CD)
REMOVED_RUNES = {
    '掠食者': 'perk-images/Styles/Domination/Predator/Predator.png',
    '无效化之法球': 'perk-images/Styles/Sorcery/NullifyingOrb/NullifyingOrb.png',
    '完美计时': 'perk-images/Styles/Inspiration/PerfectTiming/PerfectTiming.png',
    '小兵去质器': 'perk-images/Styles/Inspiration/MinionDematerializer/MinionDematerializer.png',
}

rune_icon = {}  # 首页符文名 -> 本地文件名
try:
    d = json.loads(fetch("https://ddragon.leagueoflegends.com/cdn/16.17.1/data/zh_CN/runesReforged.json"))
    actual = {}  # 实际名称 -> 完整图标路径
    for tree in d:
        for s in tree.get('slots', []):
            for r in s.get('runes', []):
                actual[r['name']] = r['icon']
    for name in RUNE_INDEX_NAMES:
        if name == '符文碎片':
            continue
        icon = actual.get(RUNE_ALIAS.get(name, name))
        if icon:
            fname = os.path.basename(icon)
            rune_icon[name] = fname
            add(DDIMG + icon, 'assets/rune/%s' % fname)
        elif name in REMOVED_RUNES:
            p = REMOVED_RUNES[name]
            fname = os.path.basename(p)
            rune_icon[name] = fname
            add(DDIMG + p, 'assets/rune/%s' % fname)
except Exception as e:
    print('runesReforged 获取失败:', e)

# 符文碎片: CD statmods 图标
try:
    files = [f for f in ls(CD + 'plugins/rcp-be-lol-game-data/global/default/v1/perk-images/statmods/')
             if f.endswith('.png')]
    pick = [f for f in files if 'adaptiveforce' in f.lower()] or files
    if pick:
        rune_icon['符文碎片'] = pick[0]
        add(CD + 'plugins/rcp-be-lol-game-data/global/default/v1/perk-images/statmods/' + pick[0],
            'assets/rune/%s' % pick[0])
except Exception as e:
    print('statmods 获取失败:', e)

# --- 职业 (CommunityDragon champion-details) ---
ROLES = {'战士': 'fighter', '法师': 'mage', '刺客': 'assassin',
         '射手': 'marksman', '坦克': 'tank', '辅助': 'support'}
for name, r in ROLES.items():
    add(CD + 'plugins/rcp-fe-lol-champion-details/global/default/role-icon-%s.png' % r,
        'assets/role/role-icon-%s.png' % r)

# --- 野怪 (CommunityDragon characters hud) ---
MONSTERS = {
    '纳什男爵': ('sru_baron/hud/baron_square.png', 'baron.png'),
    '远古巨龙': ('sru_dragon_elder/hud/dragon_square_elder.png', 'dragon_elder.png'),
    '炼狱亚龙': ('sru_dragon_fire/hud/dragon_square_fire.png', 'dragon_fire.png'),
    '山脉亚龙': ('sru_dragon_earth/hud/dragon_square_earth.png', 'dragon_earth.png'),
    '海洋亚龙': ('sru_dragon_water/hud/dragon_square_water.png', 'dragon_water.png'),
    '云端亚龙': ('sru_dragon_air/hud/dragon_air_square.png', 'dragon_air.png'),
    '海克斯亚龙': ('sru_dragon_hextech/hud/icons2d/dragon_square_hextech.png', 'dragon_hextech.png'),
    '化学科技亚龙': ('sru_dragon_chemtech/hud/icons2d/dragon_square_chemtech.png', 'dragon_chemtech.png'),
    '峡谷先锋': ('sru_riftherald/hud/sruriftherald_square.png', 'herald.png'),
    '虚空巢虫': ('tft16_pve_voidgrublarge/hud/tft16_pve_voidgrublarge_square.png', 'voidgrub.png'),
    '阿塔坎': ('sru_atakhan/hud/atakhan_v_square_128.png', 'atakhan.png'),
    '苍蓝雕纹魔像（蓝Buff）': ('sru_blue/hud/bluesentinel_square.png', 'blue.png'),
    '绯红印记树魔（红Buff）': ('sru_red/hud/brambleback_square.png', 'red.png'),
    '峡谷迅捷蟹': ('sru_crab/hud/crab_square_0.png', 'crab.png'),
    '基础野怪营地': ('sru_gromp/hud/gromp_square.png', 'gromp.png'),
    '龙魂': ('sru_dragon/hud/dragon_square.png', 'dragon_soul.png'),
}
for name, (path, fname) in MONSTERS.items():
    add(CD + 'game/assets/characters/' + path, 'assets/monster/%s' % fname)

# --- 模式 (CommunityDragon maps minimap) ---
MODES = {
    '召唤师峡谷': ('game/assets/maps/info/map11/2dlevelminimap_base_baron1.png', 'map11.png'),
    '极地大乱斗': ('game/assets/maps/info/map12/2dlevelminimap.png', 'map12.png'),
    '斗魂竞技场': ('game/assets/maps/info/map30/map_ringsofwrath_arenaa_frostbitethicket.png', 'map30.png'),
    '云顶之弈': ('game/assets/maps/info/map22/2dlevelminimap.png', 'map22.png'),
    '无限火力': ('game/assets/maps/info/map11/2dlevelminimap_infernal_baron1.png', 'map11_infernal.png'),
    '克隆大作战': ('game/assets/maps/info/map11/2dlevelminimap_cloud_baron1.png', 'map11_cloud.png'),
}
for name, (path, fname) in MODES.items():
    add(CD + path, 'assets/mode/%s' % fname)

# ============ 2. 并发下载 ============
for sub in ('spell', 'rune', 'role', 'monster', 'mode'):
    os.makedirs(os.path.join(BASE, 'assets', sub), exist_ok=True)

def dl(url, rel_abs, retries=3):
    if os.path.exists(rel_abs) and os.path.getsize(rel_abs) > 0:
        with open(rel_abs, 'rb') as f:
            if valid_img(f.read(16)):
                return 'skip'
    for i in range(retries):
        try:
            data = fetch(url)
            if not data or not valid_img(data):
                return 'invalid'
            with open(rel_abs, 'wb') as f:
                f.write(data)
            return 'ok'
        except Exception:
            if i == retries - 1:
                return 'fail'
    return 'fail'

ok = skip = 0
fails = []
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = {ex.submit(dl, u, os.path.join(BASE, r)): u for u, r in DL.items()}
    for fut in as_completed(futs):
        st = fut.result()
        if st in ('ok', 'skip'):
            ok += 1 if st == 'ok' else 0
            skip += 1 if st == 'skip' else 0
        else:
            fails.append(futs[fut])
print('下载: 成功%d 跳过%d 失败%d' % (ok, skip, len(fails)))
for u in fails:
    print('  失败:', u)

# ============ 3. 构建 href -> 本地web路径 映射 ============
def L(rel):  # 检查本地存在
    return rel if os.path.exists(os.path.join(BASE, rel.replace('/', os.sep))) else None

REPL = {}
for name, key in SUMMONERS.items():
    r = L('assets/spell/%s.png' % key)
    if r: REPL['summoners/%s.html' % name] = r
for name in RUNE_INDEX_NAMES:
    if name in rune_icon:
        r = L('assets/rune/%s' % rune_icon[name])
        if r: REPL['runes/%s.html' % name] = r
for name, (path, fname) in MONSTERS.items():
    r = L('assets/monster/%s' % fname)
    if r: REPL['monsters/%s.html' % name] = r
for name, (path, fname) in MODES.items():
    r = L('assets/mode/%s' % fname)
    if r: REPL['modes/%s.html' % name] = r
for name, r_ in ROLES.items():
    r = L('assets/role/role-icon-%s.png' % r_)
    if r: REPL['classes/%s.html' % name] = r
# 终极魔典 = 启封的秘籍符文图标(魔典)
if '启封的秘籍' in rune_icon:
    r = L('assets/rune/%s' % rune_icon['启封的秘籍'])
    if r: REPL['modes/终极魔典.html'] = r

# 地区 = 代表英雄头像(已有本地资源)
REGIONS = {
    '德玛西亚': 'Garen.png', '诺克萨斯': 'Darius.png', '艾欧尼亚': 'Ahri.png',
    '皮尔特沃夫': 'Jayce.png', '祖安': 'Jinx.png', '弗雷尔卓德': 'Ashe.png',
    '恕瑞玛': 'Azir.png', '暗影岛': 'Thresh.png', '巨神峰': 'Leona.png',
    '比尔吉沃特': 'MissFortune.png', '虚空·伊卡希亚': 'Chogath.png', '以绪塔尔': 'Qiyana.png',
    '班德尔城': 'Teemo.png', '暗裔·流亡地': 'Aatrox.png', '符文之地·流浪者': 'Ryze.png',
}
for name, png in REGIONS.items():
    r = L('assets/champion/%s' % png)
    if r: REPL['regions/%s.html' % name] = r

# 属性 = 代表装备图标(已有本地资源)
STATS = {
    '攻击力': '1036.png', '攻击速度': '1043.png', '暴击率': '1018.png', '生命偷取': '1053.png',
    '护甲穿透': '3035.png', '穿甲': '3134.png', '法术强度': '1052.png', '法术穿透': '3135.png',
    '法力值': '1027.png', '法力回复': '1004.png', '技能急速': '3158.png',
    '全能吸血（法术）': '3146.png', '生命值': '1028.png', '护甲': '1029.png',
    '魔法抗性': '1033.png', '生命回复': '1006.png', '重伤': '3123.png', '韧性': '3111.png',
    '移动速度': '1001.png', '视野范围': '3340.png', '金币获取': '2145.png',
    '冷却缩减（旧版）': '3110.png', '攻击特效': '3085.png', '咒刃': '3057.png',
    '护盾': '3190.png', '复活': '3026.png', '暴击伤害加成': '3031.png',
    '治疗削减（重伤）': '3033.png', '减速': '3116.png',
}
for name, png in STATS.items():
    r = L('assets/item/%s' % png)
    if r: REPL['stats/%s.html' % name] = r
# 真实伤害=点燃图标; 召唤师技能急速=星界洞悉符文
r = L('assets/spell/SummonerDot.png')
if r: REPL['stats/真实伤害.html'] = r
if '星界洞悉' in rune_icon:
    r = L('assets/rune/%s' % rune_icon['星界洞悉'])
    if r: REPL['stats/召唤师技能急速.html'] = r

# 基础机制 = 代表装备/符文/地图
BASICS = {
    '防御塔与建筑': 'assets/item/1501.png', '兵线': 'assets/item/2403.png',
    '视野与守卫': 'assets/item/3364.png', '经济与经验': 'assets/item/2010.png',
    '地图结构': 'assets/mode/map11.png',
}
for name, rel in BASICS.items():
    r = L(rel)
    if r: REPL['basics/%s.html' % name] = r
if '完美计时' in rune_icon:
    r = L('assets/rune/%s' % rune_icon['完美计时'])
    if r: REPL['basics/游戏阶段与运营.html'] = r

# 顶部导航卡
r = L('assets/mode/map11.png')
if r: REPL['lol_runeterra_map.html'] = r
r = L('assets/item/3031.png')
if r: REPL['lol_items.html'] = r

# 已移除符文的小兵去质器: 备用装备图标
if 'runes/小兵去质器.html' not in REPL:
    r = L('assets/item/2403.png')
    if r: REPL['runes/小兵去质器.html'] = r
# 无效化之法球图标已下架: 用同机制的装备图标(女妖面纱=法术护盾)
if 'runes/无效化之法球.html' not in REPL:
    r = L('assets/item/3102.png')
    if r: REPL['runes/无效化之法球.html'] = r

# ============ 4. 替换 index.html ============
with open(IDX, encoding='utf-8') as f:
    html = f.read()

IMG_TILE = '<img src="%s" style="width:34px;height:34px;margin-bottom:6px" alt="">'
IMG_REGION = ('<img src="%s" style="width:44px;height:44px;border-radius:12px;object-fit:cover;'
              'margin-bottom:8px;border:1px solid rgba(200,170,110,0.3)" alt="">')
IMG_NAV = '<span class="ico"><img src="%s" style="width:38px;height:38px" alt=""></span>'

replaced = []
def sub_anchor(m):
    open_tag, href, inner, close = m.group(1), m.group(2), m.group(3), m.group(4)
    rel = REPL.get(href)
    if not rel:
        return m.group(0)
    new = inner
    n = 0
    # 地区彩色方块 span
    new2, k = re.subn(r'<span style="width:44px;height:44px;[^>]*>[^<]*</span>',
                      IMG_REGION % rel, new, count=1)
    if k: new, n = new2, n + k
    # 普通emoji span
    new2, k = re.subn(r'<span style="font-size:1\.6em;margin-bottom:6px">[^<]*</span>',
                      IMG_TILE % rel, new, count=1)
    if k: new, n = new2, n + k
    # nav-card ico span
    new2, k = re.subn(r'<span class="ico">[^<]*</span>', IMG_NAV % rel, new, count=1)
    if k: new, n = new2, n + k
    if n:
        replaced.append(href)
    return open_tag + new + close

html2 = re.sub(r'(<a class="(?:champ-tile|nav-card)" href="([^"]+)"[^>]*>)(.*?)(</a>)',
               sub_anchor, html, flags=re.S)

with open(IDX, 'w', encoding='utf-8') as f:
    f.write(html2)

# ============ 5. 报告 ============
used = set(replaced)
not_in_html = [h for h in REPL if h not in used]
print('\n替换成功: %d 个' % len(replaced))
for h in sorted(replaced):
    print('  ✔', h, '->', REPL[h])
if not_in_html:
    print('映射存在但HTML未使用/未匹配:')
    for h in not_in_html:
        print('  ?', h, '->', REPL[h])
# 需要图标但未获得的(保留emoji)
all_targets = (
    ['summoners/%s.html' % n for n in SUMMONERS] +
    ['runes/%s.html' % n for n in RUNE_INDEX_NAMES] +
    ['classes/%s.html' % n for n in ROLES] +
    ['monsters/%s.html' % n for n in MONSTERS] +
    ['modes/%s.html' % n for n in list(MODES) + ['终极魔典']] +
    ['regions/%s.html' % n for n in REGIONS] +
    ['stats/%s.html' % n for n in list(STATS) + ['真实伤害', '召唤师技能急速']] +
    ['basics/%s.html' % n for n in list(BASICS) + ['游戏阶段与运营']]
)
missing = [h for h in all_targets if h not in used]
if missing:
    print('保留emoji(图标不可用):')
    for h in missing:
        print('  ✘', h)
