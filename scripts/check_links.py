#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建产物死链检查。

用法:
    python3 scripts/check_links.py site

规则:
1. 只检查真实 HTML 标签上的 href / src（不扫描 <pre><code> 里的示例代码）
2. 跳过 http(s)、mailto、tel、#、javascript、data、ftp
3. 任何以 / 开头的站内链接都视为错误 —— 本站部署在 GitHub Pages 子路径
   (/Algorithm-notes/)，根路径链接在线上必然 404
4. 目标文件必须存在于构建产物中
"""
import os
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse, unquote

SKIP_PREFIX = ('http://', 'https://', '//', 'mailto:', 'tel:', '#', 'javascript:', 'data:', 'ftp:')

# 这些 URL 是站点运行时生成的，构建时不存在
IGNORE_TARGETS = {'/search/search_index.json'}


class LinkCollector(HTMLParser):
    """只收集真实标签属性，避免把代码块里的示例 <a href="..."> 当成死链。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ('href', 'src') and value is not None:
                self.links.append(value)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def walk_html(root):
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            if name.endswith('.html'):
                yield os.path.join(dirpath, name)


def collect_links(page):
    parser = LinkCollector()
    with open(page, encoding='utf-8', errors='ignore') as fh:
        parser.feed(fh.read())
    parser.close()
    return parser.links


def resolve(site_root, page_rel, value):
    """把站内相对链接解析为构建产物中的文件路径。"""
    page_url = 'https://local.invalid' + page_rel
    parsed = urlparse(urljoin(page_url, value))
    path = unquote(parsed.path)

    rel = path.lstrip('/')
    candidate = os.path.join(site_root, rel)

    if path.endswith('/') or rel == '':
        candidate = os.path.join(candidate, 'index.html')
    elif os.path.isdir(candidate):
        # 目录链接没有尾斜杠时，浏览器/静态服务器最终打开的是目录下的 index.html
        candidate = os.path.join(candidate, 'index.html')

    return candidate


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

        for value in collect_links(page):
            value = value.strip()
            if not value or value.startswith(SKIP_PREFIX):
                continue
            if value in IGNORE_TARGETS:
                continue

            # 单斜杠开头 = 根路径链接，在 /Algorithm-notes/ 子路径部署下会 404
            if value.startswith('/'):
                problems.append((page_rel, value, '根路径绝对链接，子路径部署时会 404'))
                continue

            candidate = resolve(site_root, page_rel, value)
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
