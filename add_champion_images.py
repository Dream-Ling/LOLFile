# -*- coding: utf-8 -*-
"""
为 lol_champions_relationships.html 中的每个英雄卡片添加官方图片
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champion_data import CHAMPIONS

# 构建中文名 -> 英文名映射
NAME_MAP = {}
for c in CHAMPIONS:
    if c["name"] not in NAME_MAP:
        NAME_MAP[c["name"]] = c["en"]

# 额外手动映射（可能不在champion_data中但在HTML中的名字）
EXTRA_MAP = {
    "猪女": "Sejuani",
    "拉克斯": "Lux",
    "萨勒芬妮": "Seraphine",
    "尼菈": "Nilah",
    "韦鲁斯": "Varus",
    "妮蔻": "Neeko",
    "瑟拉斯": "Sylas",
    "乐芙兰": "Leblanc",
}

HTML_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lol_champions_relationships.html")

# 图片URL模板 - 使用Data Dragon的方形头像
IMG_URL = "https://ddragon.leagueoflegends.com/cdn/16.17.1/img/champion/{en}.png"

def main():
    with open(HTML_FILE, "r", encoding="utf-8") as f:
        html = f.read()

    # 1. 添加CSS样式（在 .champ-name 前面插入 .champ-img 样式）
    css_to_add = """
  .champ-avatar{
    width:56px;
    height:56px;
    border-radius:50%;
    border:2px solid rgba(200,170,110,0.3);
    object-fit:cover;
    flex-shrink:0;
    background:#1e2328;
    transition:all 0.3s;
  }
  .champ-card:hover .champ-avatar{
    border-color:var(--gold);
    box-shadow:0 0 12px rgba(200,170,110,0.3);
  }
  .champ-avatar-fallback{
    width:56px;
    height:56px;
    border-radius:50%;
    border:2px solid rgba(200,170,110,0.3);
    background:linear-gradient(135deg,#1e2328,#091428);
    display:flex;
    align-items:center;
    justify-content:center;
    font-size:1.3em;
    color:var(--gold);
    flex-shrink:0;
  }
  .champ-card-header{
    display:flex;
    gap:12px;
    align-items:center;
    margin-bottom:8px;
  }
  .champ-card-info{
    flex:1;
  }
"""
    # 在 .champ-name{ 之前插入新CSS
    html = html.replace("  .champ-name{", css_to_add + "  .champ-name{")

    # 2. 替换每个英雄卡片结构
    # 原始结构: <div class="champ-name">中文名</div>
    # 目标: 将champ-name和champ-title包裹在一个header div中，前面加图片

    # 找到所有 champ-name div，提取英雄名（支持嵌套span等标签）
    pattern = r'<div class="champ-name">(.*?)</div>\s*<div class="champ-title">([^<]*)</div>'

    def replace_champ(match):
        # 提取纯文本英雄名（去除嵌套span等标签）
        raw_name = match.group(1).strip()
        cn_name = re.sub(r'<[^>]+>.*?</[^>]+>', '', raw_name).strip()
        # 如果去除标签后为空，尝试取第一个文本节点
        if not cn_name:
            cn_name = re.sub(r'<[^>]+>', '', raw_name).strip()
        champ_title = match.group(2).strip()
        first_char = cn_name[0] if cn_name else "?"

        # 获取英文名
        en_name = NAME_MAP.get(cn_name) or EXTRA_MAP.get(cn_name)

        if en_name:
            img_url = IMG_URL.format(en=en_name)
            onerr = "this.outerHTML=this.alt.substring(0,1)||'?';this.className='champ-avatar-fallback';"
            img_html = '<img class="champ-avatar" src="{}" alt="{}" onerror="{}">'.format(img_url, cn_name, onerr)
        else:
            img_html = '<div class="champ-avatar-fallback">{}</div>'.format(first_char)

        header = '<div class="champ-card-header">\n      {}\n      <div class="champ-card-info">\n        <div class="champ-name">{}</div>\n        <div class="champ-title">{}</div>\n      </div>\n    </div>'.format(img_html, cn_name, champ_title)
        return header

    # 执行替换
    new_html, count = re.subn(pattern, replace_champ, html)
    print(f"已为 {count} 个英雄卡片添加图片")

    # 3. 修改 .champ-name 的样式，移除 margin-bottom（因为现在它在 header 里）
    # 不需要改CSS，原来的margin-bottom:2px仍然适用

    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write(new_html)

    print(f"HTML已更新: {HTML_FILE}")

if __name__ == "__main__":
    main()
