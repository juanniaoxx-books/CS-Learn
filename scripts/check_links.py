#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建产物死链检查。

用法:
    python3 scripts/check_links.py site

规则:
1. 只检查站内链接（href / src），跳过 http(s)、mailto、tel、#、javascript、data
2. 任何以 / 开头的站内链接都视为错误 —— 本站部署在 GitHub Pages 子路径
   (/Algorithm-notes/)，根路径链接在线上必然 404
3. 目标文件必须存在于构建产物中
"""
import os
import re
import sys
from urllib.parse import urljoin, urlparse, unquote

ATTR_RE = re.compile(r'\b(href|src)="([^"]*)"')
SKIP_PREFIX = ('http://', 'https://', '//', 'mailto:', 'tel:', '#', 'javascript:', 'data:', 'ftp:')

# 这些 URL 是站点运行时生成的，构建时不存在
IGNORE_TARGETS = {'/search/search_index.json'}


def walk_html(root):
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            if name.endswith('.html'):
                yield os.path.join(dirpath, name)


def resolve(site_root, page_rel, value):
    """把链接解析为构建产物中的文件路径，返回 (相对路径, 是否为根绝对链接)。"""
    page_url = 'https://local.invalid' + page_rel
    parsed = urlparse(urljoin(page_url, value))
    path = unquote(parsed.path)

    if path.startswith('/'):
        is_absolute = not value.startswith(('.', '/')) and False  # 仅用于根路径判断
    is_root_absolute = value.startswith('/') and not value.startswith('//')

    rel = path.lstrip('/')
    candidate = os.path.join(site_root, rel)

    if path.endswith('/') or rel == '':
        candidate = os.path.join(candidate, 'index.html')

    return candidate, is_root_absolute


def main():
    if len(sys.argv) < 2:
        print('用法: python3 scripts/check_links.py <构建目录>')
        return 2

    site_root = sys.argv[1]
    if not os.path.isdir(site_root):
        print(f'目录不存在: {site_root}')
        return 2

    problems = []

    for page in walk_html(site_root):
        page_rel = '/' + os.path.relpath(page, site_root).replace(os.sep, '/')

        # 404.html 由 Material 生成，按规范必须使用绝对路径（可被任意深度的 404 复用），
        # 因此不参与「根路径链接」检查
        if page_rel == '/404.html':
            continue
        html = open(page, encoding='utf-8', errors='ignore').read()

        for _attr, value in ATTR_RE.findall(html):
            if not value or value.startswith(SKIP_PREFIX):
                continue
            if value in IGNORE_TARGETS:
                continue

            candidate, is_root_absolute = resolve(site_root, page_rel, value)

            if is_root_absolute:
                problems.append((page_rel, value, '根路径绝对链接，子路径部署时会 404'))
                continue

            if not os.path.exists(candidate):
                problems.append((page_rel, value, '目标不存在'))

    if not problems:
        print('✅ 站内链接检查通过，没有死链。')
        return 0

    print(f'❌ 发现 {len(problems)} 处问题：\n')
    seen = set()
    for page, value, reason in problems:
        key = (page, value)
        if key in seen:
            continue
        seen.add(key)
        print(f'  {page}\n    → {value}  ({reason})')

    return 1


if __name__ == '__main__':
    sys.exit(main())
