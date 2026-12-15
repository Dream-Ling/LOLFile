# -*- coding: utf-8 -*-
"""
为 lol_champions_relationships.html 添加超链接:
  1. 卡片头像+英雄名 -> champions/XXX_英雄.html
  2. 关系描述中的 <strong>英雄名</strong> -> 英雄详情页(有页面才链接)
  3. 地区标题 -> regions/地区.html
  4. 追加链接样式
"""
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
FP = os.path.join(BASE, 'lol_champions_relationships.html')

# 1. 英雄名 -> 详情页
name2page = {}
for f in os.listdir(os.path.join(BASE, 'champions')):
    m = re.match(r'^\d+_(.+)\.html$', f)
    if m:
        name2page[m.group(1)] = 'champions/' + f

# 2. 地区名 -> 地区页
REGION_MAP = {'德玛西亚': '德玛西亚', '诺克萨斯': '诺克萨斯', '艾欧尼亚': '艾欧尼亚',
              '皮尔特沃夫': '皮尔特沃夫', '祖安': '祖安', '弗雷尔卓德': '弗雷尔卓德',
              '恕瑞玛': '恕瑞玛', '暗影岛': '暗影岛', '巨神峰': '巨神峰',
              '比尔吉沃特': '比尔吉沃特', '虚空': '虚空·伊卡希亚', '以绪塔尔': '以绪塔尔',
              '班德尔城': '班德尔城', '暗裔': '暗裔·流亡地', '符文之地·流浪者': '符文之地·流浪者'}

html = open(FP, encoding='utf-8').read()
orig = html

# ---- 卡片英雄名 (含"洛克 <span>★</span>"嵌套情况) ----
n_name = [0]
def link_name(m):
    name, span = m.group(1), m.group(2) or ''
    page = name2page.get(name.strip())
    if not page:
        return m.group(0)
    n_name[0] += 1
    return '<div class="champ-name"><a href="%s">%s</a>%s</div>' % (page, name, span)

html = re.sub(r'<div class="champ-name">([^<]*)(<span[^>]*>[^<]*</span>)?</div>', link_name, html)

# ---- 头像 img 用 alt 匹配 ----
n_av = [0]
def link_avatar(m):
    img, alt = m.group(0), m.group(1).strip()
    page = name2page.get(alt)
    if not page:
        return img
    n_av[0] += 1
    return '<a class="champ-avatar-link" href="%s">%s</a>' % (page, img)

html = re.sub(r'<img class="champ-avatar"[^>]*alt="([^"]*)"[^>]*>', link_avatar, html)

# ---- 关系描述中的 <strong>英雄名</strong> ----
n_str = [0]
no_page = set()
def link_strong(m):
    name = m.group(1).strip()
    page = name2page.get(name)
    if not page:
        no_page.add(name)
        return m.group(0)
    n_str[0] += 1
    return '<a class="rel-link" href="%s"><strong>%s</strong></a>' % (page, name)

html = re.sub(r'<strong>([^<]+)</strong>', link_strong, html)

# ---- 地区标题 ----
n_rg = [0]
def link_region(m):
    name = m.group(1).strip()
    fn = REGION_MAP.get(name)
    if not fn or not os.path.exists(os.path.join(BASE, 'regions', fn + '.html')):
        return m.group(0)
    n_rg[0] += 1
    return '<h2><a class="region-link" href="regions/%s.html">%s</a></h2>' % (fn, name)

html = re.sub(r'<h2>([^<]+)</h2>', link_region, html)

# ---- 追加链接样式 ----
CSS = '''  .champ-name a{color:inherit;text-decoration:none;transition:color .2s}
  .champ-name a:hover{color:var(--accent-bright)}
  a.champ-avatar-link{display:inline-flex;flex-shrink:0;border-radius:50%}
  a.champ-avatar-link:hover .champ-avatar{border-color:var(--gold);box-shadow:0 0 12px rgba(200,170,110,0.45)}
  a.rel-link{text-decoration:none}
  a.rel-link strong{transition:color .2s}
  a.rel-link:hover strong{color:var(--accent-bright);text-decoration:underline}
  .region-title h2 a{color:inherit;text-decoration:none;transition:color .2s}
  .region-title h2 a:hover{color:var(--gold-light)}
'''
if 'a.rel-link' not in html:
    html = html.replace('  .rel-desc strong{color:var(--gold-light)}',
                        '  .rel-desc strong{color:var(--gold-light)}\n' + CSS)

assert html != orig
with open(FP, 'w', encoding='utf-8') as f:
    f.write(html)

print('英雄名链接:', n_name[0])
print('头像链接:', n_av[0])
print('关系提及链接:', n_str[0])
print('地区标题链接:', n_rg[0])
print('无页面的提及(保留纯文本):', sorted(no_page) if no_page else '无')
