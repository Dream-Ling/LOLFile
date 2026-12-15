# -*- coding: utf-8 -*-
"""
批量生成英雄个人HTML文件（含技能信息+分阵容出装推荐）
"""
import os
import json
import html as html_lib
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champion_data import CHAMPIONS

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "champions")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 加载技能数据
SKILLS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "champion_skills.json")
with open(SKILLS_FILE, "r", encoding="utf-8") as f:
    SKILLS_DATA = json.load(f)

# ============ 出装推荐数据库（按角色定位）============
BUILDS_BY_ROLE = {
    "战士": {
        "core": ["三相之力 / 咕趟被甲", "黑色切割者", "斯特拉克的挑战护手"],
        "boots": ["铁板靴（对AD）", "水银之靴（对AP/控制）"],
        "vs_ap": ["智慧末刃", "玛莫提乌斯之噬", "自然之力"],
        "vs_ad": ["死亡之舞", "兰顿之兆", "荆棘之甲"],
        "vs_tank": ["黑色切割者", "破败王者之刃", "凡性的提醒"],
        "snowball": ["星蚀", "收集者", "夜之锋刃"]
    },
    "法师": {
        "core": ["卢登的暴风", "影焰", "灭世者的死亡之帽"],
        "boots": ["法师之靴", "明朗之靴"],
        "vs_ap": ["女妖面纱", "中娅沙漏", "深渊面具"],
        "vs_ad": ["中娅沙漏", "冰霜之心", "探索者的护臂"],
        "vs_tank": ["兰德里的折磨", "虚空之杖", "大天使之杖"],
        "snowball": ["暗夜收割者", "影焰", "无尽法球"]
    },
    "刺客": {
        "core": ["星蚀", "收集者", "夜之锋刃"],
        "boots": ["铁板靴", "明朗之靴"],
        "vs_ap": ["玛莫提乌斯之噬", "智慧末刃"],
        "vs_ad": ["守护天使", "死亡之舞"],
        "vs_tank": ["塞瑞尔达的怨恨", "黑色切割者", "凡性的提醒"],
        "snowball": ["德拉克萨的暮刃", "收集者", "夜之锋刃"]
    },
    "射手": {
        "core": ["海妖杀手", "幻影之舞", "无尽之刃"],
        "boots": ["狂战士胫甲"],
        "vs_ap": ["智慧末刃", "玛莫提乌斯之噬"],
        "vs_ad": ["死亡之舞", "守护天使", "兰顿之兆"],
        "vs_tank": ["多米尼克领主的致意", "破败王者之刃", "凡性的提醒"],
        "snowball": ["狂风之力", "收集者", "无尽之刃"]
    },
    "坦克": {
        "core": ["日炎圣盾", "荆棘之甲", "自然之力"],
        "boots": ["铁板靴", "水银之靴"],
        "vs_ap": ["自然之力", "振奋盔甲", "女妖面纱"],
        "vs_ad": ["荆棘之甲", "兰顿之兆", "冰霜之心"],
        "vs_tank": ["狂徒铠甲", "石像鬼石板甲"],
        "snowball": ["日炎圣盾", "冰霜之心", "荆棘之甲"]
    },
    "辅助": {
        "core": ["月石生辉", "瑞莱的冰晶节杖", "炽热香炉"],
        "boots": ["明朗之靴", "铁板靴"],
        "vs_ap": ["深渊面具", "鸟盾"],
        "vs_ad": ["兰顿之兆", "基克的聚合"],
        "vs_tank": ["帝国指令", "兰德里的折磨"],
        "snowball": ["舒瑞娅的战歌", "流水法杖", "炽热香炉"]
    }
}

# 特定英雄出装覆盖（常见热门英雄）
BUILDS_OVERRIDE = {
    "亚索": {"core":["不朽盾弓","幻影之舞","无尽之刃","死亡之舞"],"boots":["狂战士胫甲"],"vs_ap":["智慧末刃","玛莫提乌斯之噬"],"vs_ad":["死亡之舞","守护天使"],"vs_tank":["破败王者之刃","多米尼克领主的致意"],"snowball":["海妖杀手","收集者","无尽之刃"]},
    "金克丝": {"core":["海妖杀手","幻影之舞","无尽之刃","飓风"],"boots":["狂战士胫甲"],"vs_ap":["智慧末刃"],"vs_ad":["守护天使","死亡之舞"],"vs_tank":["多米尼克领主的致意","破败王者之刃"],"snowball":["狂风之力","收集者","无尽之刃"]},
    "盖伦": {"core":["挺进破坏者","黑色切割者","斯特拉克的挑战护手"],"boots":["铁板靴"],"vs_ap":["自然之力","智慧末刃"],"vs_ad":["死亡之舞","兰顿之兆"],"vs_tank":["黑色切割者","破败王者之刃"],"snowball":["星蚀","收集者"]},
    "阿狸": {"core":["卢登的暴风","影焰","灭世者的死亡之帽"],"boots":["法师之靴"],"vs_ap":["女妖面纱","中娅沙漏"],"vs_ad":["中娅沙漏"],"vs_tank":["虚空之杖","兰德里的折磨"],"snowball":["暗夜收割者","影焰"]},
    "阿特罗克斯": {"core":["星蚀","黑色切割者","死亡之舞"],"boots":["铁板靴"],"vs_ap":["自然之力","玛莫提乌斯之噬"],"vs_ad":["死亡之舞","斯特拉克的挑战护手"],"vs_tank":["黑色切割者","凡性的提醒"],"snowball":["星蚀","收集者"]},
    "凯特琳": {"core":["海妖杀手","风暴狂涌","无尽之刃","幻影之舞"],"boots":["狂战士胫甲"],"vs_ap":["智慧末刃"],"vs_ad":["守护天使"],"vs_tank":["多米尼克领主的致意","破败王者之刃"],"snowball":["狂风之力","收集者"]},
    "锐雯": {"core":["星蚀","黑色切割者","死亡之舞"],"boots":["铁板靴","明朗之靴"],"vs_ap":["玛莫提乌斯之噬","自然之力"],"vs_ad":["死亡之舞","守护天使"],"vs_tank":["黑色切割者","凡性的提醒"],"snowball":["星蚀","收集者","夜之锋刃"]},
    "拉克丝": {"core":["卢登的暴风","影焰","灭世者的死亡之帽"],"boots":["法师之靴"],"vs_ap":["女妖面纱","中娅沙漏"],"vs_ad":["中娅沙漏","探索者的护臂"],"vs_tank":["虚空之杖","兰德里的折磨"],"snowball":["暗夜收割者","影焰"]},
    "卡莎": {"core":["海妖杀手","纳什之牙","飓风","灭世者的死亡之帽"],"boots":["攻速靴"],"vs_ap":["智慧末刃"],"vs_ad":["守护天使"],"vs_tank":["多米尼克领主的致意","破败王者之刃"],"snowball":["狂风之力","收集者"]},
    "杰斯": {"core":["星蚀","魔切","夜之锋刃","黑色切割者"],"boots":["明朗之靴","铁板靴"],"vs_ap":["玛莫提乌斯之噬"],"vs_ad":["死亡之舞"],"vs_tank":["黑色切割者","塞瑞尔达的怨恨"],"snowball":["星蚀","收集者"]},
    "蔚": {"core":["星蚀","黑色切割者","死亡之舞"],"boots":["铁板靴","水银之靴"],"vs_ap":["自然之力","玛莫提乌斯之噬"],"vs_ad":["死亡之舞","兰顿之兆"],"vs_tank":["黑色切割者","破败王者之刃"],"snowball":["星蚀","收集者"]},
    "劫": {"core":["星蚀","收集者","夜之锋刃"],"boots":["明朗之靴","铁板靴"],"vs_ap":["玛莫提乌斯之噬"],"vs_ad":["守护天使","死亡之舞"],"vs_tank":["黑色切割者","塞瑞尔达的怨恨"],"snowball":["德拉克萨的暮刃","收集者"]},
    "佛耶戈": {"core":["海妖杀手","破败王者之刃","不朽盾弓"],"boots":["狂战士胫甲"],"vs_ap":["智慧末刃","玛莫提乌斯之噬"],"vs_ad":["死亡之舞","守护天使"],"vs_tank":["破败王者之刃","多米尼克领主的致意"],"snowball":["海妖杀手","收集者"]},
}

def get_build(champ_name, role):
    """获取英雄出装推荐"""
    if champ_name in BUILDS_OVERRIDE:
        return BUILDS_OVERRIDE[champ_name]
    return BUILDS_BY_ROLE.get(role, BUILDS_BY_ROLE["战士"])

def get_skill_en_key(en_name):
    """将英文名转为Data Dragon的key"""
    # 特殊映射
    mapping = {
        "AurelionSol": "AurelionSol",
        "DrMundo": "DrMundo",
        "ChoGath": "ChoGath",
        "KogMaw": "KogMaw",
        "Khazix": "Khazix",
        "MissFortune": "MissFortune",
        "MonkeyKing": "MonkeyKing",
        "TwistedFate": "TwistedFate",
        "XinZhao": "XinZhao",
        "LeeSin": "LeeSin",
        "MasterYi": "MasterYi",
        "Velkoz": "Velkoz",
        "RekSai": "RekSai",
        "TahmKench": "TahmKench",
        "JarvanIV": "JarvanIV",
        "Belveth": "Bel'veth" if "Bel'veth" in SKILLS_DATA else "Belveth",
    }
    # 直接匹配
    if en_name in SKILLS_DATA:
        return en_name
    if mapping.get(en_name) in SKILLS_DATA:
        return mapping[en_name]
    # 尝试模糊匹配
    for key in SKILLS_DATA:
        if key.lower() == en_name.lower():
            return key
    return None

# HTML模板
TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} · {title} | 英雄联盟英雄故事</title>
<style>
  :root {{
    --gold:#c8aa6e;
    --gold-light:#f0e6d2;
    --bg:#0a1428;
    --bg-card:#091428;
    --text:#fef7e0;
    --text-dim:#a09b8c;
    --accent:#0ac8b9;
  }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:"Microsoft YaHei","PingFang SC",sans-serif; background:linear-gradient(135deg,#0a1428 0%,#1a2332 50%,#0a1428 100%); background-attachment:fixed; color:var(--text); min-height:100vh; }}
  .hero {{ position:relative; height:45vh; min-height:320px; overflow:hidden; display:flex; align-items:flex-end; justify-content:center; }}
  .hero-img {{ position:absolute; top:0; left:0; right:0; width:100%; height:100%; object-fit:cover; object-position:top center; opacity:0.45; z-index:0; }}
  .hero-overlay {{ position:absolute; bottom:0; left:0; right:0; height:100%; background:linear-gradient(180deg,transparent 30%,rgba(10,20,40,0.9) 80%,#0a1428 100%); z-index:1; }}
  .hero-info {{ position:relative; z-index:2; text-align:center; padding:20px; max-width:700px; }}
  .hero-name {{ font-size:3em; background:linear-gradient(180deg,var(--gold-light) 0%,var(--gold) 100%); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; letter-spacing:3px; text-shadow:0 0 30px rgba(200,170,110,0.3); margin-bottom:5px; }}
  .hero-title {{ color:var(--text-dim); font-style:italic; font-size:1.2em; margin-bottom:12px; }}
  .hero-tags {{ display:flex; justify-content:center; gap:8px; flex-wrap:wrap; }}
  .tag {{ font-size:0.75em; padding:3px 12px; border-radius:12px; background:rgba(200,170,110,0.15); color:var(--gold-light); border:1px solid rgba(200,170,110,0.3); }}
  .content {{ max-width:820px; margin:0 auto; padding:30px 20px 60px; }}
  .section {{ margin-bottom:40px; scroll-margin-top:20px; }}
  .section h2 {{ color:var(--gold); font-size:1.3em; margin-bottom:18px; padding-bottom:8px; border-bottom:1px solid rgba(200,170,110,0.2); display:flex; align-items:center; gap:8px; }}
  .section h2::before {{ content:''; display:inline-block; width:4px; height:18px; background:var(--accent); border-radius:2px; }}
  .story {{ font-size:1em; line-height:1.9; color:var(--text); text-align:justify; text-indent:2em; }}

  /* 技能区 */
  .skills-grid {{ display:grid; grid-template-columns:1fr; gap:15px; }}
  .skill-card {{ display:flex; gap:15px; padding:15px; background:var(--bg-card); border:1px solid rgba(200,170,110,0.15); border-radius:8px; transition:all 0.3s; align-items:flex-start; }}
  .skill-card:hover {{ border-color:var(--gold); background:#1e2328; transform:translateX(5px); }}
  .skill-img {{ width:56px; height:56px; border-radius:8px; flex-shrink:0; border:2px solid rgba(200,170,110,0.3); object-fit:cover; }}
  .skill-img-placeholder {{ width:56px; height:56px; border-radius:8px; flex-shrink:0; border:2px solid rgba(200,170,110,0.3); background:linear-gradient(135deg,#1e2328,#091428); display:flex; align-items:center; justify-content:center; font-size:1.2em; color:var(--gold); }}
  .skill-info {{ flex:1; min-width:0; }}
  .skill-header {{ display:flex; align-items:center; gap:8px; margin-bottom:6px; }}
  .skill-key {{ font-size:0.7em; padding:2px 8px; border-radius:6px; background:rgba(10,200,185,0.2); color:var(--accent); font-weight:bold; min-width:30px; text-align:center; }}
  .skill-name {{ font-size:1.05em; color:var(--gold-light); font-weight:600; }}
  .skill-desc {{ font-size:0.82em; color:var(--text-dim); line-height:1.7; }}
  .skill-desc {{ color:var(--text-dim); }}

  /* 出装区 */
  .build-tabs {{ display:flex; gap:6px; margin-bottom:18px; flex-wrap:wrap; }}
  .build-tab {{ padding:8px 16px; font-size:0.85em; border:1px solid rgba(200,170,110,0.2); background:var(--bg-card); color:var(--text-dim); border-radius:20px; cursor:pointer; transition:all 0.3s; }}
  .build-tab.active {{ background:rgba(200,170,110,0.2); color:var(--gold-light); border-color:var(--gold); }}
  .build-content {{ display:none; }}
  .build-content.active {{ display:block; animation:fadeIn 0.3s; }}
  @keyframes fadeIn {{ from{{opacity:0;transform:translateY(10px)}} to{{opacity:1;transform:translateY(0)}} }}
  .build-items {{ display:flex; flex-wrap:wrap; gap:10px; }}
  .item-card {{ display:flex; align-items:center; gap:8px; padding:10px 14px; background:var(--bg-card); border:1px solid rgba(200,170,110,0.15); border-radius:8px; transition:all 0.2s; }}
  .item-card:hover {{ border-color:var(--gold); background:#1e2328; }}
  .item-num {{ width:22px; height:22px; border-radius:50%; background:rgba(10,200,185,0.2); color:var(--accent); font-size:0.75em; display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
  .item-name {{ font-size:0.88em; color:var(--text); }}
  .build-label {{ font-size:0.85em; color:var(--gold); margin:15px 0 10px; font-weight:600; }}

  /* 关系区 */
  .rels-list {{ list-style:none; }}
  .rel-item {{ padding:12px 15px; margin-bottom:10px; background:var(--bg-card); border:1px solid rgba(200,170,110,0.15); border-radius:8px; display:flex; gap:12px; align-items:flex-start; transition:all 0.3s; }}
  .rel-item:hover {{ border-color:var(--gold); background:#1e2328; transform:translateX(5px); }}
  .rel-type {{ flex-shrink:0; font-size:0.7em; padding:3px 8px; border-radius:8px; font-weight:bold; min-width:50px; text-align:center; margin-top:2px; }}
  .rel-love {{ background:rgba(232,67,147,0.2); color:#ff6b9d; }}
  .rel-rival {{ background:rgba(230,126,34,0.2); color:#f39c12; }}
  .rel-family {{ background:rgba(52,152,219,0.2); color:#5dade2; }}
  .rel-master {{ background:rgba(155,89,182,0.2); color:#bb8fce; }}
  .rel-ally {{ background:rgba(39,174,96,0.2); color:#58d68d; }}
  .rel-enemy {{ background:rgba(192,57,43,0.2); color:#ec7063; }}
  .rel-other {{ background:rgba(160,155,140,0.2); color:#d3cbb9; }}
  .rel-desc {{ color:var(--text-dim); flex:1; line-height:1.7; }}
  .rel-desc strong {{ color:var(--gold-light); }}
  .back-nav {{ text-align:center; padding:20px; border-top:1px solid rgba(200,170,110,0.2); }}
  .back-nav a {{ color:var(--gold); text-decoration:none; font-size:0.9em; transition:color 0.2s; }}
  .back-nav a:hover {{ color:var(--gold-light); }}
  .img-fallback {{ position:absolute; top:0;left:0;right:0;bottom:0; background:linear-gradient(135deg,#0a1428,#1a2332); z-index:0; }}
  @media(max-width:768px) {{ .hero-name{{font-size:2em}} .skill-card{{flex-direction:column}} }}
</style>
</head>
<body>

<div class="hero">
  <div class="img-fallback"></div>
  <img class="hero-img" src="{img_url}" alt="{name}原画" onerror="this.style.display='none'">
  <div class="hero-overlay"></div>
  <div class="hero-info">
    <div class="hero-name">{name}</div>
    <div class="hero-title">{title}</div>
    <div class="hero-tags">
      <span class="tag">{region}</span>
      <span class="tag">{role}</span>
      <span class="tag">{en}</span>
      {release_tag}
    </div>
  </div>
</div>

<div class="content">

  <div class="section" id="story">
    <h2>背景故事</h2>
    <p class="story">{story_escaped}</p>
  </div>

  <div class="section" id="skills">
    <h2>技能信息</h2>
    <div class="skills-grid">
      {skills_html}
    </div>
  </div>

  <div class="section" id="builds">
    <h2>出装推荐</h2>
    <div class="build-tabs">
      <div class="build-tab active" onclick="switchBuild(this,'build-core')">标准核心</div>
      <div class="build-tab" onclick="switchBuild(this,'build-vsap')">对抗AP阵容</div>
      <div class="build-tab" onclick="switchBuild(this,'build-vsad')">对抗AD阵容</div>
      <div class="build-tab" onclick="switchBuild(this,'build-vstank')">对抗坦克阵容</div>
      <div class="build-tab" onclick="switchBuild(this,'build-snowball')">滚雪球出装</div>
    </div>

    <div class="build-content active" id="build-core">
      <div class="build-label">核心装备</div>
      <div class="build-items">{build_core_items}</div>
      <div class="build-label">鞋子选择</div>
      <div class="build-items">{build_boots_items}</div>
    </div>
    <div class="build-content" id="build-vsap">
      <div class="build-label">对抗AP阵容推荐</div>
      <div class="build-items">{build_vsap_items}</div>
    </div>
    <div class="build-content" id="build-vsad">
      <div class="build-label">对抗AD阵容推荐</div>
      <div class="build-items">{build_vsad_items}</div>
    </div>
    <div class="build-content" id="build-vstank">
      <div class="build-label">对抗坦克阵容推荐</div>
      <div class="build-items">{build_vstank_items}</div>
    </div>
    <div class="build-content" id="build-snowball">
      <div class="build-label">滚雪球/优势局出装</div>
      <div class="build-items">{build_snowball_items}</div>
    </div>
  </div>

  <div class="section" id="rels">
    <h2>人物关系</h2>
    <ul class="rels-list">
      {rels_html}
    </ul>
  </div>

</div>

<div class="back-nav">
  <a href="../lol_champions_relationships.html">&larr; 返回英雄关系总览</a>
  &nbsp;|&nbsp;
  <a href="../lol_runeterra_map.html">查看符文之地地图</a>
</div>

<script>
function switchBuild(tab, contentId) {{
  document.querySelectorAll('.build-tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.build-content').forEach(c => c.classList.remove('active'));
  tab.classList.add('active');
  document.getElementById(contentId).classList.add('active');
}}
</script>

</body>
</html>"""

REL_TYPE_MAP = {
    "恋人":"rel-love","亲族":"rel-family","盟友":"rel-ally","宿敌":"rel-rival",
    "仇敌":"rel-enemy","师徒":"rel-master","其他":"rel-other",
}

def generate_skills_html(en_name):
    """生成技能HTML"""
    dd_key = get_skill_en_key(en_name)
    if not dd_key or dd_key not in SKILLS_DATA:
        return '<p style="color:var(--text-dim)">技能数据加载中...</p>'

    champ_skills = SKILLS_DATA[dd_key]
    spells = champ_skills.get("spells", [])
    if not spells:
        return '<p style="color:var(--text-dim)">暂无技能数据</p>'

    skills_html = ""
    for spell in spells:
        key = spell.get("key", "")
        name = spell.get("name", "")
        desc = spell.get("description", "")
        img_url = spell.get("image", "")

        # 清理描述中的HTML标签
        import re
        desc_clean = re.sub(r'<[^>]+>', '', desc).strip()
        desc_escaped = html_lib.escape(desc_clean)

        if img_url:
            img_html = f'<img class="skill-img" src="{img_url}" alt="{name}" onerror="this.outerHTML=\'<div class=\\\'skill-img-placeholder\\\'>{key}</div>\'">'
        else:
            img_html = f'<div class="skill-img-placeholder">{key}</div>'

        skills_html += f"""      <div class="skill-card">
        {img_html}
        <div class="skill-info">
          <div class="skill-header">
            <span class="skill-key">{key}</span>
            <span class="skill-name">{html_lib.escape(name)}</span>
          </div>
          <div class="skill-desc">{desc_escaped}</div>
        </div>
      </div>
"""

    return skills_html

def generate_build_items_html(items_list):
    """生成出装物品HTML"""
    items_html = ""
    for i, item in enumerate(items_list, 1):
        items_html += f'        <div class="item-card"><span class="item-num">{i}</span><span class="item-name">{html_lib.escape(item)}</span></div>\n'
    return items_html

def generate_champion_html(champ):
    """为单个英雄生成HTML"""
    name = champ["name"]
    en = champ["en"]
    title = champ["title"]
    region = champ.get("region","符文之地")
    role = champ.get("role","战士")
    story = champ.get("story","暂无背景故事。")
    release = champ.get("release","")
    rels = champ.get("rels",[])

    # 原画URL
    img_url = f"https://ddragon.leagueoflegends.com/cdn/img/champion/splash/{en}_0.jpg"
    story_escaped = html_lib.escape(story).replace("\n","<br>\n      ")
    release_tag = f'<span class="tag">上线 {release}</span>' if release else ""

    # 技能HTML
    skills_html = generate_skills_html(en)

    # 出装推荐
    build = get_build(name, role)
    build_core = generate_build_items_html(build.get("core",[]))
    build_boots = generate_build_items_html(build.get("boots",[]))
    build_vsap = generate_build_items_html(build.get("vs_ap",[]))
    build_vsad = generate_build_items_html(build.get("vs_ad",[]))
    build_vstank = generate_build_items_html(build.get("vs_tank",[]))
    build_snowball = generate_build_items_html(build.get("snowball",[]))

    # 关系列表
    rels_html = ""
    for rel_type, rel_desc in rels:
        css_class = REL_TYPE_MAP.get(rel_type, "rel-other")
        desc_escaped = html_lib.escape(rel_desc)
        rels_html += f"""      <li class="rel-item">
        <span class="rel-type {css_class}">{html_lib.escape(rel_type)}</span>
        <span class="rel-desc">{desc_escaped}</span>
      </li>
"""

    return TEMPLATE.format(
        name=html_lib.escape(name), title=html_lib.escape(title),
        region=html_lib.escape(region), role=html_lib.escape(role),
        en=html_lib.escape(en), story_escaped=story_escaped,
        rels_html=rels_html, img_url=img_url, release_tag=release_tag,
        skills_html=skills_html,
        build_core_items=build_core, build_boots_items=build_boots,
        build_vsap_items=build_vsap, build_vsad_items=build_vsad,
        build_vstank_items=build_vstank, build_snowball_items=build_snowball,
    )

def main():
    seen = set()
    unique = []
    for c in CHAMPIONS:
        if c["name"] not in seen:
            seen.add(c["name"])
            unique.append(c)

    print(f"共 {len(unique)} 位英雄（去重后）")
    print(f"技能数据库: {len(SKILLS_DATA)} 位英雄\n")

    generated = 0
    no_skills = []
    for champ in unique:
        name = champ["name"]
        en = champ["en"]
        filename = f"{name}.html"
        filepath = os.path.join(OUTPUT_DIR, filename)

        # 检查技能数据是否存在
        dd_key = get_skill_en_key(en)
        has_skills = dd_key is not None
        if not has_skills:
            no_skills.append(name)

        html_content = generate_champion_html(champ)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)

        generated += 1
        status = "✓技能" if has_skills else "✗无技能数据"
        print(f"  [{generated:3d}/{len(unique)}] {name} [{champ['role']}] {status}")

    print(f"\n完成！共生成 {generated} 个英雄HTML文件")
    print(f"输出目录: {OUTPUT_DIR}")
    if no_skills:
        print(f"\n⚠ {len(no_skills)} 位英雄未找到技能数据: {', '.join(no_skills[:10])}{'...' if len(no_skills)>10 else ''}")

if __name__ == "__main__":
    main()
