# -*- coding: utf-8 -*-
"""
全站体检:
  1. HTML 标签配对检查(未闭合/错位闭合)
  2. href 链接 -> 本地文件存在性
  3. img src -> 本地文件存在性
  4. 重复链接包裹检测(a嵌套a)
"""
import os
import re
import io
import sys
from html.parser import HTMLParser
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
BASE = os.path.dirname(os.path.abspath(__file__))

VOID = {'meta', 'br', 'img', 'link', 'input', 'hr', 'area', 'base', 'col', 'embed',
        'source', 'track', 'wbr'}

# 收集所有HTML
htmls = []
for root, dirs, fs in os.walk(BASE):
    dirs[:] = [d for d in dirs if d not in ('assets', '__pycache__', '.git')]
    for f in fs:
        if f.endswith('.html'):
            htmls.append(os.path.join(root, f))
htmls.sort()

class Checker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []
        self.links = []
        self.imgs = []
        self.a_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        if tag == 'a':
            d = dict(attrs)
            self.links.append((d.get('href', ''), self.getpos()))
            if self.a_depth > 0 and self.errors is not None:
                self.errors.append(('a嵌套a', self.getpos()))
            self.a_depth += 1
        self.stack.append((tag, self.getpos()))

    def handle_startendtag(self, tag, attrs):
        if tag == 'img':
            d = dict(attrs)
            self.imgs.append((d.get('src', ''), self.getpos()))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag == 'a':
            self.a_depth = max(0, self.a_depth - 1)
        if not self.stack:
            self.errors.append(('多余闭合 </%s>' % tag, self.getpos()))
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
        else:
            # 尝试在栈中找到匹配(错误恢复: 弹出到匹配为止)
            names = [t for t, _ in self.stack]
            if tag in names:
                idx = len(names) - 1 - names[::-1].index(tag)
                unclosed = self.stack[idx + 1:]
                if unclosed:
                    self.errors.append(('未闭合 %s(至%d处)' % (
                        ','.join(t for t, _ in unclosed[:3]), self.stack[idx][1][0]), self.stack[idx][1]))
                del self.stack[idx:]
            else:
                self.errors.append(('错位闭合 </%s>' % tag, self.getpos()))

tag_err = {}      # file -> [err]
bad_links = {}    # file -> [(href, pos)]
bad_imgs = {}     # file -> [(src, pos)]

for fp in htmls:
    try:
        h = open(fp, encoding='utf-8').read()
    except Exception as e:
        tag_err.setdefault(fp, []).append(('读取失败', e))
        continue
    c = Checker()
    try:
        c.feed(h)
        c.close()
    except Exception as e:
        tag_err.setdefault(fp, []).append(('解析异常', repr(e)[:60]))
        continue
    if c.stack:
        tag_err.setdefault(fp, []).append(
            ('文件尾未闭合 %s' % ','.join(t for t, _ in c.stack[-4:]), c.stack[-1][1]))
    if c.errors:
        tag_err.setdefault(fp, []).extend(c.errors[:5])

    rel_dir = os.path.dirname(fp)
    for href, pos in c.links:
        if not href or href.startswith(('http', '#', 'javascript:', 'mailto:')):
            continue
        target = href.split('#')[0]
        if not target:
            continue
        if not os.path.exists(os.path.join(rel_dir, target)):
            bad_links.setdefault(fp, []).append((href, pos))
    for src, pos in c.imgs:
        if not src or src.startswith(('http', 'data:')):
            continue
        if not os.path.exists(os.path.join(rel_dir, src)):
            bad_imgs.setdefault(fp, []).append((src, pos))

# ============ 报告 ============
print('=' * 70)
print('检查文件总数: %d 个HTML' % len(htmls))

print('\n【1】HTML结构错误 (标签配对/a嵌套): %d 个文件' % len(tag_err))
for fp, errs in sorted(tag_err.items()):
    print('  %s' % os.path.relpath(fp, BASE))
    for e, pos in errs:
        print('     - %s @L%s' % (e, pos[0] if isinstance(pos, tuple) else pos))

print('\n【2】失效链接: %d 个文件' % len(bad_links))
total_bad = sum(len(v) for v in bad_links.values())
print('     失效链接总数: %d' % total_bad)
for fp, ls in sorted(bad_links.items())[:30]:
    print('  %s (%d个)' % (os.path.relpath(fp, BASE), len(ls)))
    for href, pos in ls[:5]:
        print('     - %s @L%s' % (href, pos[0]))

print('\n【3】失效图片: %d 个文件' % len(bad_imgs))
total_bi = sum(len(v) for v in bad_imgs.values())
print('     失效图片总数: %d' % total_bi)
for fp, ls in sorted(bad_imgs.items())[:30]:
    print('  %s (%d个)' % (os.path.relpath(fp, BASE), len(ls)))
    for src, pos in ls[:5]:
        print('     - %s @L%s' % (src, pos[0]))

if not tag_err and not bad_links and not bad_imgs:
    print('\n全部通过, 无任何问题')
