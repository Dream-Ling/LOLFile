# -*- coding: utf-8 -*-
"""
从Riot Data Dragon获取全装备数据（中文）
并生成 lol_items.html 装备详解页面
"""
import json
import urllib.request
import ssl
import os
import re
import html as html_lib

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# ============ 装备上线时间映射 ============
# 格式: "装备ID": "上线赛季/版本"
RELEASE_DATES = {
    # S1 原始装备 (2009-2010)
    "3031": "S1初期(2009)", "3078": "S1初期(2009)", "3026": "S1初期(2009)",
    "3083": "S1初期(2009)", "3023": "S1初期(2009)", "3041": "S1初期(2009)",
    "3006": "S1初期(2009)", "3047": "S1初期(2009)", "3111": "S1初期(2009)",
    "3020": "S1初期(2009)", "3158": "S1初期(2009)", "3009": "S1初期(2009)",
    "3068": "S1初期(2009)", "3076": "S1初期(2009)", "3065": "S1初期(2009)",
    "3001": "S1初期(2009)", "3116": "S1初期(2009)", "3003": "S1初期(2009)",
    "3151": "S1初期(2009)", "3157": "S1初期(2009)", "3102": "S1初期(2009)",
    "3085": "S1初期(2009)", "3072": "S1初期(2009)", "3094": "S1初期(2009)",
    "3086": "S1初期(2009)", "3043": "S1初期(2009)", "3074": "S1初期(2009)",
    "3071": "S1初期(2009)", "3036": "S1初期(2009)", "3135": "S1初期(2009)",
    "3089": "S1初期(2009)", "3117": "S1初期(2009)", "3115": "S1初期(2009)",
    "3046": "S1初期(2009)", "3101": "S1初期(2009)", "3060": "S1初期(2009)",
    # S3赛季新增 (2013)
    "3153": "S3(2013)", "3143": "S3(2013)", "3190": "S3(2013)",
    "3165": "S3(2013)", "3800": "S3(2013)", "3801": "S3(2013)",
    "3147": "S3(2013)", "3179": "S3(2013)", "3142": "S3(2013)",
    "3742": "S3(2013)", "3800": "S3(2013)",
    # S4赛季 (2014)
    "3053": "S4(2014)", "3050": "S4(2014)", "3222": "S4(2014)",
    # S5赛季 (2015)
    "3056": "S5(2015)", "3742": "S5(2015)",
    # S6赛季 (2016)
    "3812": "S6(2016)", "3814": "S6(2016)", "3147": "S6(2016)",
    # S7赛季 (2017)
    "3005": "S7(2017)", "3011": "S7(2017)",
    # S8赛季 (2018)
    "3152": "S8(2018)", "3194": "S8(2018)", "3146": "S8(2018)",
    # S9赛季 (2019)
    "3001": "S9(2019)", "3152": "S9(2019)",
    # S10赛季-神话系统 (2020)
    "6630": "S10(2020)", "6631": "S10(2020)", "6632": "S10(2020)",
    "6633": "S10(2020)", "6639": "S10(2020)", "6630": "S10(2020)",
    "6617": "S10(2020)", "6616": "S10(2020)", "6630": "S10(2020)",
    "4633": "S10(2020)", "4636": "S10(2020)", "4628": "S10(2020)",
    "4642": "S10(2020)", "4644": "S10(2020)", "4645": "S10(2020)",
    "4630": "S10(2020)", "6691": "S10(2020)", "6692": "S10(2020)",
    "6693": "S10(2020)", "6694": "S10(2020)", "6695": "S10(2020)",
    "6696": "S10(2020)", "6671": "S10(2020)", "6672": "S10(2020)",
    "6673": "S10(2020)", "6674": "S10(2020)", "6675": "S10(2020)",
    "6653": "S10(2020)", "6655": "S10(2020)", "6656": "S10(2020)",
    "6611": "S10(2020)", "6613": "S10(2020)", "6614": "S10(2020)",
    "6615": "S10(2020)", "6630": "S10(2020)",
    # S11赛季 (2021)
    "6675": "S11(2021)", "6616": "S11(2021)", "3508": "S11(2021)",
    "3124": "S11(2021)", "3193": "S11(2021)", "3181": "S11(2021)",
    "3011": "S11(2021)", "3092": "S11(2021)",
    # S12赛季 (2022)
    "3181": "S12(2022)", "3190": "S12(2022)",
    # S13赛季 (2023)
    "3110": "S13(2023)", "3742": "S13(2023)",
    # S14赛季-装备重做 (2024)
    "3074": "S14重做(2024)", "3153": "S14重做(2024)", "3031": "S14重做(2024)",
    "3046": "S14重做(2024)", "3001": "S14重做(2024)", "3135": "S14重做(2024)",
    "3071": "S14重做(2024)", "3026": "S14重做(2024)", "3157": "S14重做(2024)",
    "3102": "S14重做(2024)", "3068": "S14重做(2024)", "3065": "S14重做(2024)",
    "3076": "S14重做(2024)", "3110": "S14重做(2024)", "3143": "S14重做(2024)",
    "3085": "S14重做(2024)", "3094": "S14重做(2024)", "3115": "S14重做(2024)",
    "3151": "S14重做(2024)", "3165": "S14重做(2024)", "3194": "S14重做(2024)",
    # S15赛季 (2025)
    "6701": "S15(2025)", "6702": "S15(2025)",
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VERSION_API = "https://ddragon.leagueoflegends.com/api/versions.json"
ITEM_DATA_URL = "https://ddragon.leagueoflegends.com/cdn/{version}/data/zh_CN/item.json"
ITEM_IMG_URL = "https://ddragon.leagueoflegends.com/cdn/{version}/img/item/{id}.png"

# 装备适配分析（按装备ID推荐角色和阵容）
ITEM_GUIDE = {
    # ===== 装备推荐 =====
    # 攻速暴击装备
    "3031": {"roles":["射手","战士"],"comp":"需要暴击的核心输出位，适合依赖普攻的英雄","champions":"亚索、金克丝、凯特琳、霞"},
    "3046": {"roles":["射手","战士"],"comp":"提供幻影和移速，适合需要拉扯的射手","champions":"金克丝、凯特琳、薇恩、亚索"},
    "3153": {"roles":["射手","战士","刺客"],"comp":"对抗高血量坦克阵容的核心装备，提供百分比伤害","champions":"薇恩、卡莎、维鲁斯、佛耶戈"},
    "3094": {"roles":["射手"],"comp":"提供射程和攻速，适合需要超远距离输出的射手","champions":"凯特琳、艾希、金克丝"},
    "3085": {"roles":["射手"],"comp":"提供AOE清线能力，适合需要快速清线的射手","champions":"金克丝、卡莎、希维尔"},
    "3072": {"roles":["射手","战士"],"comp":"提供续航和拉扯能力，适合需要持续作战的战士/射手","champions":"泰达米尔、艾希、克格莫"},
    "3124": {"roles":["战士","射手"],"comp":"提供攻击特效伤害，适合混合伤害输出的英雄","champions":"卡莎、凯隐、维鲁斯"},
    "6675": {"roles":["射手"],"comp":"提供暴击和斩杀，适合需要稳定暴击的射手","champions":"凯特琳、金克丝、艾希"},

    # 攻击力装备
    "3074": {"roles":["战士","刺客"],"comp":"提供高额AD和清线主动效果，适合战士刺客","champions":"锐雯、劫、泰隆、阿特罗克斯"},
    "3508": {"roles":["射手"],"comp":"提供暴击和回蓝，适合需要频繁使用技能的射手","champions":"厄运小姐、伊泽瑞尔、卢锡安"},
    "3071": {"roles":["战士","射手"],"comp":"提供穿甲和冷却缩减，适合对抗坦克阵容","champions":"德莱厄斯、盖伦、卡兹克、杰斯"},
    "3036": {"roles":["射手"],"comp":"提供高额暴击和护甲穿透，对抗坦克必备","champions":"金克丝、凯特琳、薇恩、克格莫"},
    "3026": {"roles":["射手","法师"],"comp":"提供复活效果，适合需要容错率的输出位","champions":"金克丝、卡莎、劫、阿狸"},
    "3041": {"roles":["射手","刺客"],"comp":"叠层后提供高额AD，适合前期优势滚雪球","champions":"卡兹克、雷恩加尔、德莱文、莎弥拉"},
    "3142": {"roles":["刺客","战士"],"comp":"提供穿甲和主动加速，适合需要切入的刺客","champions":"劫、泰隆、卡兹克、锐雯"},

    # 法师装备
    "3041": {"roles":["刺客"],"comp":"叠层装备，适合滚雪球","champions":"卡兹克、雷恩加尔"},
    "3157": {"roles":["法师","刺客"],"comp":"提供护甲和金身主动，对抗AD刺客/物理爆发必备","champions":"阿狸、拉克丝、辛德拉、卡特琳娜、卡萨丁"},
    "3001": {"roles":["法师","坦克"],"comp":"提供魔抗削减，适合对抗AP阵容的近战法师/坦克","champions":"莫德凯撒、斯维因、阿木木、加里奥"},
    "3135": {"roles":["法师"],"comp":"提供高额法穿，对抗高魔抗坦克阵容核心","champions":"阿狸、拉克丝、辛德拉、维克斯"},
    "3151": {"roles":["法师"],"comp":"提供百分比法术伤害，对抗高血量坦克必备","champions":"维克斯、马尔扎哈、兰博、辛德拉"},
    "3116": {"roles":["法师","辅助"],"comp":"提供减速控制，适合需要风筝和控制的法师","champions":"维克斯、马尔扎哈、奥莉安娜、瑞兹"},
    "3003": {"roles":["法师"],"comp":"提供蓝量和法强成长，适合需要频繁施法的法师","champions":"瑞兹、卡萨丁、奥莉安娜、科加斯"},
    "3115": {"roles":["法师","射手"],"comp":"提供攻速和法术特效，适合混合输出的英雄","champions":"卡莎、凯隐、提莫、妮菈"},
    "4628": {"roles":["法师"],"comp":"提供法术暴发和移速，适合需要机动性的法师","champions":"阿狸、辛德拉、阿卡丽、佐伊"},
    "4636": {"roles":["法师"],"comp":"提供百分比生命法术伤害，适合对抗坦克","champions":"兰博、马尔扎哈、维克斯、奥莉安娜"},
    "3157": {"roles":["法师","刺客"],"comp":"中娅沙漏，提供金身保命，对抗物理爆发必备","champions":"阿狸、辛德拉、卡特琳娜、卡萨丁"},
    "3102": {"roles":["法师","坦克"],"comp":"女妖面纱，提供魔抗和法术护盾，对抗AP先手必备","champions":"阿狸、拉克丝、泰隆、弗拉基米尔"},
    "3165": {"roles":["法师"],"comp":"提供法术强度和重伤，对抗高回复阵容必备","champions":"辛德拉、维克斯、马尔扎哈、奥莉安娜"},
    "3152": {"roles":["法师","刺客"],"comp":"提供法术穿透和追击能力，适合刺客型法师","champions":"阿卡丽、伊芙琳、卡萨丁、艾克"},

    # 穿甲装备
    "3147": {"roles":["刺客"],"comp":"提供高额穿甲和视野，适合需要隐身的刺客","champions":"劫、泰隆、卡兹克、雷恩加尔"},
    "3814": {"roles":["刺客","射手"],"comp":"提供穿甲和护盾，对抗AP爆发适合","champions":"劫、泰隆、锐雯、厄运小姐"},
    "3147": {"roles":["刺客"],"comp":"夜之锋刃，提供穿甲和隐身，适合刺客切入","champions":"劫、泰隆、卡兹克"},
    "3179": {"roles":["刺客"],"comp":"提供穿甲和冷却缩减，适合需要频繁技能的刺客","champions":"劫、泰隆、卡兹克、锐雯"},
    "6693": {"roles":["刺客"],"comp":"提供穿甲和减速，适合需要留人的刺客","champions":"劫、泰隆、卡兹克"},

    # 坦克装备
    "3068": {"roles":["坦克","战士"],"comp":"日炎圣盾，提供清线和坦度，适合近战坦克/战士","champions":"德莱厄斯、盖伦、塞恩、奥恩"},
    "3076": {"roles":["坦克"],"comp":"荆棘之甲，提供重伤和反伤，对抗高回复AD阵容必备","champions":"布隆、塞恩、蕾欧娜、阿木木"},
    "3065": {"roles":["坦克","战士"],"comp":"自然之力，提供魔抗和移速，对抗AP阵容核心","champions":"德莱厄斯、盖伦、塞恩、奥恩"},
    "3742": {"roles":["坦克","战士"],"comp":"提供护甲和加速，适合需要开团的坦克","champions":"蕾欧娜、布隆、塞恩、诺提勒斯"},
    "3110": {"roles":["坦克","辅助"],"comp":"冰霜之心，提供护甲和攻速削减，对抗攻速AD阵容","champions":"布隆、蕾欧娜、慎、瑞兹"},
    "3193": {"roles":["坦克","战士"],"comp":"提供双抗和减伤，适合需要持续作战的坦克","champions":"塞恩、奥恩、加里奥、慎"},
    "3025": {"roles":["法师","坦克"],"comp":"提供护甲和法术特效，适合近战法师","champions":"弗拉基米尔、斯维因、莫德凯撒、瑞兹"},
    "3742": {"roles":["坦克","战士"],"comp":":提供护甲和主动加速，适合开团坦克","champions":"蕾欧娜、布隆、塞恩"},
    "3194": {"roles":["坦克"],"comp":"自适应外壳，提供减伤和生命恢复，对抗混合伤害","champions":"塞恩、奥恩、阿木木、布隆"},
    "4404": {"roles":["坦克","辅助"],"comp":"提供双抗和复活，适合需要容错率的坦克/辅助","champions":"布隆、蕾欧娜、慎、塔里克"},

    # 辅助装备
    "3107": {"roles":["辅助"],"comp":"鸟盾，提供团队护盾，保护ADC核心必备","champions":"娑娜、璐璐、卡尔玛、塔里克、布隆"},
    "3504": {"roles":["辅助"],"comp":"炽热香炉，提供攻速和吸血buff，保护攻速射手必备","champions":"璐璐、娑娜、卡尔玛、米利欧"},
    "3011": {"roles":["辅助"],"comp":"提供治疗和视野，适合需要回复的辅助","champions":"索拉卡、娜美、米利欧"},
    "3222": {"roles":["辅助"],"comp":"提供魔抗和减控，保护队友对抗AP控制","champions":"璐璐、娑娜、索拉卡"},
    "3050": {"roles":["辅助","坦克"],"comp":":基克的聚合，提供减速和爆发buff，适合配合ADC","champions":"布隆、蕾欧娜、诺提勒斯、慎"},
    "3092": {"roles":["辅助","法师"],"comp":"提供AP和主动控制，适合AP型辅助","champions":"卡尔玛、娑娜、拉克丝(辅助)"},
    "6616": {"roles":["辅助"],"comp":"月石生辉，提供持续治疗，适合保护型辅助","champions":"索拉卡、璐璐、娑娜、米利欧"},
    "6617": {"roles":["辅助"],"comp":"流水法杖，提供AP和移速，适合AP辅助","champions":"娑娜、卡尔玛、璐璐、娜美"},

    # 鞋子
    "3047": {"roles":["全角色"],"comp":"铁板靴，减少普攻伤害，对抗AD阵容/射手必备","champions":"所有近战英雄"},
    "3111": {"roles":["全角色"],"comp":"水银之靴，提供魔抗和减控，对抗AP/控制阵容必备","champions":"所有英雄"},
    "3006": {"roles":["射手"],"comp":"狂战士胫甲，提供攻速，射手核心鞋","champions":"金克丝、凯特琳、薇恩、艾希"},
    "3020": {"roles":["法师"],"comp":"法师之靴，提供法穿，法师核心鞋","champions":"阿狸、拉克丝、辛德拉、奥莉安娜"},
    "3158": {"roles":["法师","辅助","刺客"],"comp":"明朗之靴，提供冷却缩减和召唤师技能缩减","champions":"卡萨丁、泰隆、璐璐、娑娜"},
    "3009": {"roles":["战士","坦克"],"comp":"轻灵之靴，提供移速和减减速","champions":"盖伦、德莱厄斯、锐雯"},

    # 生命值/生存装备
    "3053": {"roles":["战士","坦克"],"comp":"斯特拉克的挑战护手，提供生命值和护盾，战士生存核心","champions":"盖伦、德莱厄斯、锐雯、阿特罗克斯"},
    "3071": {"roles":["战士"],"comp":"黑色切割者，提供穿甲和生命值，战士对抗坦克必备","champions":"德莱厄斯、盖伦、锐雯、杰斯"},
    "6333": {"roles":["战士","射手"],"comp":"死亡之舞，提供AD和减伤，适合持续作战","champions":"锐雯、亚索、赫卡里姆、艾瑞莉娅"},
    "3742": {"roles":["坦克","战士"],"comp":"亡灵板甲，提供护甲和加速，开团追人核心","champions":"蕾欧娜、布隆、塞恩、德莱厄斯"},

    # 其他功能性装备
    "3157": {"roles":["法师"],"comp":"中娅沙漏，金身保命，对抗物理爆发","champions":"阿狸、辛德拉、卡萨丁"},
    "3143": {"roles":["坦克","辅助"],"comp":"兰顿之兆，减少暴击伤害，对抗暴击射手必备","champions":"布隆、蕾欧娜、塞恩、慎"},
    "3800": {"roles":["坦克","战士"],"comp":"冰霜之锤，提供减速和控制，适合追击型战士","champions":"盖伦、德莱厄斯、泰达米尔"},
}

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def clean_html(text):
    """清理HTML标签，保留纯文本"""
    text = re.sub(r'<br\s*/?>', ' ', text)
    text = re.sub(r'<[^>]+>', '', text)
    return text.strip()

def parse_cooldown(description):
    """从装备描述中解析冷却时间"""
    # 匹配 "冷却时间：60秒" "冷却: 60秒" "冷却时间 60" 等模式
    patterns = [
        r'冷却时间[：:]\s*(\d+(?:\.\d+)?)\s*秒',
        r'冷却[：:]\s*(\d+(?:\.\d+)?)\s*秒',
        r'冷却时间\s*(\d+(?:\.\d+)?)\s*秒',
        r'(\d+(?:\.\d+)?)\s*秒.*冷却',
        r'冷却[：:]\s*(\d+)\s*(?:秒|s)',
    ]
    for pattern in patterns:
        match = re.search(pattern, description, re.IGNORECASE)
        if match:
            return f"{match.group(1)}秒"
    # 检查是否有 "无冷却" 或 "被动" 暗示无主动
    if "无冷却" in description:
        return "无"
    return "—"

def get_category_sort_key(item):
    """获取装备分类排序权重（类别优先，同类按价格降序）"""
    tags = item["tags"]
    name = item["name"]
    gold = item["gold_total"]

    if "Boots" in tags or "靴" in name or "胫甲" in name:
        cat = 4  # 鞋子
    elif gold >= 2500:
        cat = 1  # 传说
    elif gold >= 1000:
        cat = 2  # 史诗
    elif gold > 0:
        cat = 3  # 基础
    else:
        cat = 5  # 其他

    return (cat, -gold)

def main():
    # 获取版本
    print("获取版本列表...")
    try:
        versions = fetch_json(VERSION_API)
        version = versions[0]
    except:
        version = "16.17.1"
    print(f"版本: {version}")

    # 获取装备数据
    print("获取装备数据...")
    data = fetch_json(ITEM_DATA_URL.format(version=version))
    items_raw = data.get("data", {})
    print(f"获取到 {len(items_raw)} 件装备")

    # 处理装备数据
    items = []
    for item_id, info in items_raw.items():
        # 跳过一些非正常装备（如消耗品、地图专属等）
        gold = info.get("gold", {})
        if gold.get("purchasable", False) and gold.get("total", 0) > 0:
            tags = info.get("tags", [])
            stats = info.get("stats", {})

            # 提取关键属性
            stat_lines = []
            stat_map = {
                "FlatPhysicalDamageMod": "攻击力",
                "FlatMagicDamageMod": "法术强度",
                "FlatArmorMod": "护甲",
                "FlatSpellBlockMod": "魔法抗性",
                "FlatHPPoolMod": "生命值",
                "FlatMPPoolMod": "法力值",
                "FlatMovementSpeedMod": "移动速度",
                "PercentMovementSpeedMod": "移动速度(%)",
                "FlatAttackSpeedMod": "攻击速度",
                "FlatCritChanceMod": "暴击率",
                "FlatLifeStealMod": "生命偷取",
                "PercentLifeStealMod": "生命偷取(%)",
                "FlatHPRegenMod": "生命回复",
                "FlatMPRegenMod": "法力回复",
                "FlatCooldownReductionMod": "冷却缩减",
                "PercentAttackSpeedMod": "攻击速度(%)",
                "PercentPhysicalDamageMod": "物理伤害(%)",
                "PercentMagicDamageMod": "法术伤害(%)",
                "PercentArmorPenetrationMod": "护甲穿透(%)",
                "PercentMagicPenetrationMod": "法术穿透(%)",
                "FlatArmorPenetrationMod": "固定护甲穿透",
                "FlatMagicPenetrationMod": "固定法术穿透",
                "PercentHPPoolMod": "生命值(%)",
                "PercentMovementSpeedMod": "移速(%)",
            }

            for stat_key, stat_val in stats.items():
                if stat_val != 0:
                    display_name = stat_map.get(stat_key, stat_key)
                    if "%" in display_name or "Percent" in stat_key:
                        stat_lines.append(f"{display_name}: {stat_val*100:.0f}%")
                    else:
                        stat_lines.append(f"{display_name}: {stat_val:+.0f}")

            description = clean_html(info.get("description", ""))
            # 解析冷却时间
            cooldown = parse_cooldown(description)
            # 限制描述长度
            if len(description) > 500:
                description = description[:500] + "..."

            # 获取上线时间
            release_date = RELEASE_DATES.get(item_id, "—")

            # 判断是否在国服（召唤师峡谷 map 11）可用
            maps = info.get("maps", {})
            modes = info.get("modes", [])
            available_on_sr = maps.get("11", False)

            # 判断停用状态和原因
            disabled = False
            disabled_reason = ""
            if not available_on_sr:
                disabled = True
                if modes:
                    mode_names = {
                        "ARENA": "斗技场",
                        "NEXUS_BLITZ": "闪击战",
                        "URF": "URF模式",
                        "CLASSIC": "经典模式",
                        "ARAM": "大乱斗",
                        "TUTORIAL": "新手教程",
                    }
                    mode_list = [mode_names.get(m, m) for m in modes]
                    disabled_reason = f"仅限{'/'.join(mode_list)}模式"
                else:
                    disabled_reason = "召唤师峡谷不可用"
            elif "Arena" in tags:
                disabled = True
                disabled_reason = "斗技场专属装备"

            # 获取适配信息
            guide = ITEM_GUIDE.get(item_id, {})

            items.append({
                "id": item_id,
                "name": info.get("name", ""),
                "description": description,
                "gold_total": gold.get("total", 0),
                "gold_base": gold.get("base", 0),
                "gold_sell": gold.get("sell", 0),
                "tags": tags,
                "stats": stat_lines,
                "image": f"assets/item/{item_id}.png",
                "plaintext": info.get("plaintext", ""),
                "roles": guide.get("roles", []),
                "comp": guide.get("comp", ""),
                "champions": guide.get("champions", ""),
                "disabled": disabled,
                "disabled_reason": disabled_reason,
                "cooldown": cooldown,
                "release_date": release_date,
                "category_sort": get_category_sort_key({
                    "tags": tags, "name": info.get("name",""), "gold_total": gold.get("total",0)
                }),
            })

    # 按类别排序（同类按价格降序）
    items.sort(key=lambda x: x["category_sort"])

    # 关联独立详情页(由 generate_item_pages.py 生成)
    pages_file = os.path.join(BASE_DIR, "item_pages.json")
    if os.path.exists(pages_file):
        with open(pages_file, encoding="utf-8") as f:
            item_pages = json.load(f)
        for it in items:
            if it["id"] in item_pages:
                it["page"] = item_pages[it["id"]]

    print(f"有效装备: {len(items)} 件")

    # 生成HTML
    print("生成HTML文件...")
    generate_html(items, version)
    print("完成!")

def generate_html(items, version):
    """生成装备详解HTML"""

    # 按类型分类
    categories = {
        "传说装备": [],
        "史诗装备": [],
        "鞋子": [],
        "基础装备": [],
        "消耗品": [],
        "其他": [],
    }

    for item in items:
        tags = item["tags"]
        name = item["name"]
        gold = item["gold_total"]

        # 简单分类
        if "Boots" in tags or "鞋子" in name or "靴" in name or "胫甲" in name:
            categories["鞋子"].append(item)
        elif gold >= 2500:
            categories["传说装备"].append(item)
        elif gold >= 1000:
            categories["史诗装备"].append(item)
        elif gold > 0 and gold < 1000:
            categories["基础装备"].append(item)
        else:
            categories["其他"].append(item)

    # 生成JSON数据
    items_json = json.dumps(items, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>英雄联盟全装备详解 | 属性与适配分析</title>
<style>
  :root {{
    --gold:#c8aa6e;
    --gold-light:#f0e6d2;
    --bg:#0a1428;
    --bg-card:#091428;
    --bg-card-hover:#1e2328;
    --text:#fef7e0;
    --text-dim:#a09b8c;
    --accent:#0ac8b9;
    --ad:#c0392b;
    --ap:#9b59b6;
    --tank:#27ae60;
    --support:#f1c40f;
  }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:"Microsoft YaHei","PingFang SC",sans-serif; background:linear-gradient(135deg,#0a1428 0%,#1a2332 50%,#0a1428 100%); background-attachment:fixed; color:var(--text); min-height:100vh; }}
  .header {{ text-align:center; padding:50px 20px 30px; border-bottom:2px solid var(--gold); background:radial-gradient(ellipse at center,rgba(0,90,130,0.3) 0%,transparent 70%); }}
  .header h1 {{ font-size:2.5em; background:linear-gradient(180deg,var(--gold-light) 0%,var(--gold) 100%); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; letter-spacing:3px; margin-bottom:8px; }}
  .header p {{ color:var(--text-dim); }}
  .stats-bar {{ display:flex; justify-content:center; gap:40px; margin-top:20px; flex-wrap:wrap; }}
  .stat-item {{ text-align:center; }}
  .stat-num {{ font-size:2em; color:var(--accent); font-weight:bold; }}
  .stat-label {{ font-size:0.8em; color:var(--text-dim); }}
  .controls {{ position:sticky; top:0; z-index:100; background:rgba(10,20,40,0.95); backdrop-filter:blur(10px); padding:12px 20px; border-bottom:1px solid rgba(200,170,110,0.3); box-shadow:0 4px 20px rgba(0,0,0,0.4); }}
  .controls-inner {{ max-width:1400px; margin:0 auto; display:flex; gap:12px; align-items:center; flex-wrap:wrap; justify-content:center; }}
  .search-box {{ flex:1; min-width:200px; max-width:400px; padding:10px 16px; background:var(--bg-card); border:1px solid rgba(200,170,110,0.3); border-radius:8px; color:var(--text); font-size:0.9em; outline:none; transition:border-color 0.3s; }}
  .search-box:focus {{ border-color:var(--gold); }}
  .search-box::placeholder {{ color:var(--text-dim); }}
  .filter-btn {{ padding:6px 14px; font-size:0.8em; border:1px solid rgba(200,170,110,0.2); background:var(--bg-card); color:var(--text-dim); border-radius:20px; cursor:pointer; transition:all 0.3s; }}
  .filter-btn.active {{ background:rgba(200,170,110,0.2); color:var(--gold-light); border-color:var(--gold); }}
  .filter-btn:hover {{ border-color:var(--gold); }}
  .container {{ max-width:1400px; margin:0 auto; padding:30px 20px; }}
  .item-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:18px; }}
  .item-card {{ background:var(--bg-card); border:1px solid rgba(200,170,110,0.15); border-radius:10px; padding:16px; transition:all 0.3s; position:relative; overflow:hidden; }}
  .item-card::before {{ content:''; position:absolute; top:0;left:0;right:0; height:2px; background:linear-gradient(90deg,transparent,var(--accent),transparent); opacity:0; transition:opacity 0.3s; }}
  .item-card:hover {{ background:var(--bg-card-hover); border-color:var(--gold); transform:translateY(-3px); box-shadow:0 8px 25px rgba(0,0,0,0.4); }}
  .item-card:hover::before {{ opacity:1; }}
  .item-header {{ display:flex; gap:12px; align-items:flex-start; margin-bottom:12px; }}
  .item-img {{ width:48px; height:48px; border-radius:8px; flex-shrink:0; border:2px solid rgba(200,170,110,0.3); object-fit:cover; background:#1e2328; }}
  .item-img-fallback {{ width:48px; height:48px; border-radius:8px; flex-shrink:0; border:2px solid rgba(200,170,110,0.3); background:linear-gradient(135deg,#1e2328,#091428); display:flex; align-items:center; justify-content:center; font-size:0.7em; color:var(--text-dim); text-align:center; }}
  .item-name {{ font-size:1.05em; color:var(--gold-light); font-weight:600; margin-bottom:2px; }}
  .item-gold {{ font-size:0.8em; color:#f1c40f; }}
  .item-stats {{ margin:8px 0; }}
  .stat-line {{ font-size:0.78em; color:var(--accent); padding:2px 0; }}
  .item-desc {{ font-size:0.78em; color:var(--text-dim); line-height:1.6; margin:8px 0; max-height:80px; overflow:hidden; transition:max-height 0.3s; }}
  .item-card:hover .item-desc {{ max-height:300px; }}
  .item-card.disabled {{ opacity:0.6; border-color:rgba(192,57,43,0.4); }}
  .item-card.disabled:hover {{ border-color:rgba(192,57,43,0.6); }}
  .item-card.disabled .item-img {{ filter:grayscale(1); }}
  .disabled-badge {{ display:inline-block; font-size:0.6em; padding:2px 8px; border-radius:8px; background:rgba(192,57,43,0.3); color:#e74c3c; border:1px solid rgba(192,57,43,0.4); margin-left:6px; vertical-align:middle; font-weight:bold; }}
  .disabled-reason {{ font-size:0.7em; color:#e74c3c; margin-top:4px; opacity:0.8; }}
  .item-guide {{ margin-top:10px; padding-top:10px; border-top:1px dashed rgba(200,170,110,0.1); }}
  .guide-roles {{ display:flex; gap:4px; flex-wrap:wrap; margin-bottom:6px; }}
  .role-tag {{ font-size:0.65em; padding:2px 8px; border-radius:8px; font-weight:bold; }}
  .role-战士 {{ background:rgba(192,57,43,0.2); color:#ec7063; }}
  .role-法师 {{ background:rgba(155,89,182,0.2); color:#bb8fce; }}
  .role-刺客 {{ background:rgba(230,126,34,0.2); color:#f39c12; }}
  .role-射手 {{ background:rgba(52,152,219,0.2); color:#5dade2; }}
  .role-坦克 {{ background:rgba(39,174,96,0.2); color:#58d68d; }}
  .role-辅助 {{ background:rgba(241,196,15,0.2); color:#f7dc6f; }}
  .role-全角色 {{ background:rgba(160,155,140,0.2); color:#d3cbb9; }}
  .guide-comp {{ font-size:0.75em; color:var(--text-dim); line-height:1.5; margin-bottom:4px; }}
  .guide-champs {{ font-size:0.72em; color:var(--gold); }}
  .no-guide {{ font-size:0.75em; color:var(--text-dim); font-style:italic; opacity:0.5; }}
  .item-meta {{ display:flex; gap:10px; flex-wrap:wrap; margin-top:6px; }}
  .meta-badge {{ font-size:0.68em; padding:2px 8px; border-radius:6px; background:rgba(0,90,130,0.2); color:#5dade2; border:1px solid rgba(0,90,130,0.3); }}
  .meta-cd {{ background:rgba(10,200,185,0.15); color:var(--accent); border-color:rgba(10,200,185,0.3); }}
  .meta-release {{ background:rgba(155,89,182,0.15); color:#bb8fce; border-color:rgba(155,89,182,0.3); }}
  .meta-page {{ background:rgba(200,170,110,0.18); color:var(--gold-light); border-color:rgba(200,170,110,0.4); font-weight:bold; }}
  footer {{ text-align:center; padding:30px 20px; border-top:1px solid rgba(200,170,110,0.2); color:var(--text-dim); font-size:0.8em; }}
  .empty-msg {{ text-align:center; padding:40px; color:var(--text-dim); }}
  @media(max-width:768px) {{ .header h1 {{ font-size:1.6em; }} .item-grid {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>

<header class="header">
  <h1>英雄联盟 全装备详解</h1>
  <p>每件装备的属性、效果与适配英雄分析 · Data Dragon v{version}</p>
  <div class="stats-bar">
    <div class="stat-item"><div class="stat-num">{len(items)}</div><div class="stat-label">装备总数</div></div>
    <div class="stat-item"><div class="stat-num">{len(categories["传说装备"])}</div><div class="stat-label">传说装备</div></div>
    <div class="stat-item"><div class="stat-num">{len(categories["史诗装备"])}</div><div class="stat-label">史诗装备</div></div>
    <div class="stat-item"><div class="stat-num">{len(categories["鞋子"])}</div><div class="stat-label">鞋子</div></div>
    <div class="stat-item"><div class="stat-num" style="color:#58d68d">{sum(1 for i in items if not i["disabled"])}</div><div class="stat-label">国服启用</div></div>
    <div class="stat-item"><div class="stat-num" style="color:#e74c3c">{sum(1 for i in items if i["disabled"])}</div><div class="stat-label">国服已停用</div></div>
  </div>
</header>

<div class="controls">
  <div class="controls-inner">
    <input type="text" class="search-box" id="search" placeholder="搜索装备名称..." oninput="filterItems()">
    <button class="filter-btn active" onclick="setFilter(this,'all')">全部</button>
    <button class="filter-btn" onclick="setFilter(this,'legendary')">传说</button>
    <button class="filter-btn" onclick="setFilter(this,'epic')">史诗</button>
    <button class="filter-btn" onclick="setFilter(this,'boots')">鞋子</button>
    <button class="filter-btn" onclick="setFilter(this,'basic')">基础</button>
    <button class="filter-btn" onclick="setFilter(this,'ad')">攻击力</button>
    <button class="filter-btn" onclick="setFilter(this,'ap')">法术强度</button>
    <button class="filter-btn" onclick="setFilter(this,'tank')">坦克</button>
    <button class="filter-btn" onclick="setFilter(this,'support')">辅助</button>
    <button class="filter-btn" onclick="setFilter(this,'enabled')" style="border-color:rgba(39,174,96,0.4);color:#58d68d">国服启用</button>
    <button class="filter-btn" onclick="setFilter(this,'disabled')" style="border-color:rgba(192,57,43,0.4);color:#e74c3c">国服已停用</button>
  </div>
</div>

<div class="container">
  <div class="item-grid" id="itemGrid"></div>
  <div class="empty-msg" id="emptyMsg" style="display:none">未找到匹配的装备</div>
</div>

<footer>
  <p>装备数据来源：Riot Games Data Dragon v{version}（中文简体）</p>
  <p>适配分析基于游戏版本主流出装，实际出装请根据对局灵活调整</p>
</footer>

<script>
const allItems = {items_json};

const grid = document.getElementById('itemGrid');
const searchBox = document.getElementById('search');
const emptyMsg = document.getElementById('emptyMsg');
let currentFilter = 'all';

function getCategory(item) {{
  const gold = item.gold_total;
  const tags = item.tags;
  const name = item.name;
  if (tags.includes('Boots') || name.includes('靴') || name.includes('胫甲') || name.includes('之靴')) return 'boots';
  if (gold >= 2500) return 'legendary';
  if (gold >= 1000) return 'epic';
  return 'basic';
}}

function getRoleClass(role) {{
  const map = {{'战士':'战士','法师':'法师','刺客':'刺客','射手':'射手','坦克':'坦克','辅助':'辅助','全角色':'全角色'}};
  return map[role] || '全角色';
}}

function renderItems(items) {{
  grid.innerHTML = '';
  if (items.length === 0) {{
    emptyMsg.style.display = 'block';
    return;
  }}
  emptyMsg.style.display = 'none';

  items.forEach(item => {{
    const card = document.createElement('div');
    card.className = 'item-card' + (item.disabled ? ' disabled' : '');

    const statsHtml = item.stats.map(s => `<div class="stat-line">${{s}}</div>`).join('');

    const rolesHtml = item.roles.length > 0
      ? item.roles.map(r => `<span class="role-tag role-${{r}}">${{r}}</span>`).join('')
      : '';

    const guideHtml = item.comp
      ? `<div class="item-guide">
          ${{rolesHtml ? `<div class="guide-roles">${{rolesHtml}}</div>` : ''}}
          <div class="guide-comp">${{item.comp}}</div>
          ${{item.champions ? `<div class="guide-champs">推荐英雄：${{item.champions}}</div>` : ''}}
        </div>`
      : '<div class="no-guide">暂无适配分析</div>';

    const disabledHtml = item.disabled
      ? `<span class="disabled-badge">国服已停用</span><div class="disabled-reason">${{item.disabled_reason}}</div>`
      : '';

    card.innerHTML = `
      <div class="item-header">
        <img class="item-img" src="${{item.image}}" alt="${{item.name}}" onerror="this.outerHTML='<div class=\\'item-img-fallback\\'>${{item.name}}</div>'">
        <div>
          <div class="item-name">${{item.name}}${{disabledHtml}}</div>
          <div class="item-gold">💰 ${{item.gold_total}} 金币</div>
        </div>
      </div>
      ${{statsHtml ? `<div class="item-stats">${{statsHtml}}</div>` : ''}}
      <div class="item-meta">
        <span class="meta-badge meta-cd">⏱ 冷却: ${{item.cooldown}}</span>
        <span class="meta-badge meta-release">📅 ${{item.release_date}}</span>
        ${{item.page ? '<span class="meta-badge meta-page">详情 →</span>' : ''}}
      </div>
      <div class="item-desc">${{item.description}}</div>
      ${{guideHtml}}
    `;
    if (item.page) {{
      card.style.cursor = 'pointer';
      card.title = '点击查看' + item.name + '详情';
      card.onclick = () => {{ window.location.href = 'items/' + item.page; }};
    }}
    grid.appendChild(card);
  }});
}}

function filterItems() {{
  const query = searchBox.value.toLowerCase().trim();
  const filtered = allItems.filter(item => {{
    // 搜索匹配
    const matchesSearch = !query || item.name.toLowerCase().includes(query) || item.description.toLowerCase().includes(query);

    // 分类匹配
    let matchesFilter = true;
    const cat = getCategory(item);
    switch(currentFilter) {{
      case 'legendary': matchesFilter = cat === 'legendary'; break;
      case 'epic': matchesFilter = cat === 'epic'; break;
      case 'boots': matchesFilter = cat === 'boots'; break;
      case 'basic': matchesFilter = cat === 'basic'; break;
      case 'ad': matchesFilter = item.stats.some(s => s.includes('攻击力')); break;
      case 'ap': matchesFilter = item.stats.some(s => s.includes('法术强度')); break;
      case 'tank': matchesFilter = item.stats.some(s => s.includes('护甲') || s.includes('生命值')) && !item.stats.some(s => s.includes('攻击力') || s.includes('法术强度')); break;
      case 'support': matchesFilter = item.roles.includes('辅助'); break;
      case 'enabled': matchesFilter = !item.disabled; break;
      case 'disabled': matchesFilter = item.disabled; break;
      case 'all': matchesFilter = true; break;
    }}

    return matchesSearch && matchesFilter;
  }});
  renderItems(filtered);
}}

function setFilter(btn, filter) {{
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  currentFilter = filter;
  filterItems();
}}

// 初始渲染
renderItems(allItems);
</script>

</body>
</html>"""

    output_path = os.path.join(BASE_DIR, "lol_items.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"HTML已保存到: {output_path}")

if __name__ == "__main__":
    main()
