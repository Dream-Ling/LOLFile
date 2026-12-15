# -*- coding: utf-8 -*-
"""
下载所有HTML引用的外部资源到本地 assets/ 目录, 并把引用改为相对路径
目录结构:
  assets/champion/  英雄方形头像
  assets/splash/    英雄原画
  assets/spell/     技能图标
  assets/passive/   被动图标
  assets/item/      装备图标
路径替换规则:
  根目录HTML:  assets/xxx/文件名
  champions/: ../assets/xxx/文件名
"""
import os
import re
import ssl
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# ---------- 1. 收集全部外部资源URL ----------
files = []
for root, dirs, fs in os.walk(BASE):
    if '__pycache__' in root or os.path.basename(root) == 'assets':
        continue
    for f in fs:
        if f.endswith('.html'):
            files.append(os.path.join(root, f))

url_pat = re.compile(r'https://ddragon\.leagueoflegends\.com/cdn(?:/16\.17\.1)?/img/([A-Za-z0-9_]+)/([A-Za-z0-9_.]+)')

def classify(cat, fname):
    if cat == 'champion' and fname.endswith('.jpg'):
        return 'splash'
    return {'champion': 'champion', 'spell': 'spell',
            'passive': 'passive', 'item': 'item'}.get(cat)

tasks = {}  # url -> (本地相对路径)
for fp in files:
    h = open(fp, encoding='utf-8').read()
    for m in url_pat.finditer(h):
        url = m.group(0)
        if url in tasks:
            continue
        cat = classify(m.group(1), m.group(2))
        if cat:
            tasks[url] = os.path.join('assets', cat, m.group(2))

print('待下载资源(唯一):', len(tasks))

# ---------- 2. 并发下载 ----------
os.makedirs(ASSETS, exist_ok=True)
for sub in ('champion', 'splash', 'spell', 'passive', 'item'):
    os.makedirs(os.path.join(ASSETS, sub), exist_ok=True)

def fetch(url, local_abs, retries=3):
    if os.path.exists(local_abs) and os.path.getsize(local_abs) > 0:
        return (url, 'skip')
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            data = urllib.request.urlopen(req, context=ctx, timeout=30).read()
            if not data:
                return (url, 'empty')
            with open(local_abs, 'wb') as f:
                f.write(data)
            return (url, 'ok')
        except Exception as e:
            if i == retries - 1:
                return (url, 'fail:{}'.format(e))
    return (url, 'fail')

ok = fail = skip = 0
fails = []
with ThreadPoolExecutor(max_workers=16) as ex:
    futs = {ex.submit(fetch, u, os.path.join(BASE, rel)): u for u, rel in tasks.items()}
    done = 0
    for fut in as_completed(futs):
        url, status = fut.result()
        done += 1
        if status == 'ok':
            ok += 1
        elif status == 'skip':
            skip += 1
        else:
            fail += 1
            fails.append((url, status))
        if done % 200 == 0:
            print('  进度 {}/{} (成功{} 跳过{} 失败{})'.format(done, len(tasks), ok, skip, fail))

print('下载完成: 成功{} 跳过(已存在){} 失败{}'.format(ok, skip, fail))
for u, s in fails[:20]:
    print('  失败:', u, '|', s)

# ---------- 3. 改写HTML引用为本地路径 ----------
def rewrite(html, prefix):
    def r1(m):
        cat = 'splash' if (m.group(1) == 'champion' and m.group(2).endswith('.jpg')) else m.group(1)
        return '{}assets/{}/{}'.format(prefix, cat, m.group(2))
    return url_pat.sub(r1, html)

changed = 0
total_refs = 0
for fp in files:
    with open(fp, encoding='utf-8') as f:
        h = f.read()
    prefix = '../' if os.path.basename(os.path.dirname(fp)) == 'champions' else ''
    new = rewrite(h, prefix)
    if new != h:
        total_refs += len(url_pat.findall(h))
        with open(fp, 'w', encoding='utf-8') as f:
            f.write(new)
        changed += 1

print('改写文件数:', changed, '| 改写引用总数:', total_refs)

# ---------- 4. 校验: 残留外部引用 ----------
leftover = 0
for fp in files:
    h = open(fp, encoding='utf-8').read()
    leftover += len(url_pat.findall(h))
print('残留ddragon引用:', leftover)
