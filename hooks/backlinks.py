#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双向链接 / 反向链接。

不引入新的链接语法：直接读取笔记里已有的 Markdown / HTML 内链，
构建出「本文引用了谁」和「谁引用了本文」两张表，渲染时放在正文末尾。

- 只统计指向站内页面的链接
- 跳过代码块、外部链接、图片、PDF 和页内锚点
- 标题优先用 nav 里的标题
- 反向链接在页面 context 里渲染，不写进 page.content，避免污染搜索索引
"""

from __future__ import annotations

import html as html_lib
import posixpath
import re
from pathlib import Path
from urllib.parse import unquote

_docs_dir = ""
_nav_labels: dict[str, str] = {}
_nav_order: dict[str, int] = {}
_titles: dict[str, str] = {}
_urls: dict[str, str] = {}
_url_to_src: dict[str, str] = {}
_outgoing: dict[str, set[str]] = {}
_incoming: dict[str, set[str]] = {}

_FENCE_RE = re.compile(r"(?ms)^\s*```.*?^\s*```\s*$|^\s*~~~.*?^\s*~~~\s*$")
_CHECKLIST_RE = re.compile(r"(?ms)^\s*```checklist\s*\n(.*?)^\s*```\s*$")
_CHECKLIST_HREF_RE = re.compile(r"(?m)^\s*href:\s*(.+?)\s*$")
_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_INLINE_CODE_RE = re.compile(r"`[^`]*`")
_MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)")
_HTML_LINK_RE = re.compile(r'href=["\']([^"\']+)["\']')
_REF_DEF_RE = re.compile(r"(?m)^\s*\[([^\]]+)\]\s*:\s*(\S+)")
_REF_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\[([^\]]*)\]")
_TITLE_RE = re.compile(r"^#\s+(.+)$", re.M)
_FRONT_TITLE_RE = re.compile(r"^title:\s*(.+)$", re.M)


def _collect_value(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from _collect_value(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _collect_value(item)


def _walk_nav(value, label=None):
    if isinstance(value, str):
        if label:
            _nav_labels.setdefault(value, label)
        _nav_order.setdefault(value, len(_nav_order))
        return
    if isinstance(value, list):
        for item in value:
            _walk_nav(item, label)
        return
    if isinstance(value, dict):
        for next_label, child in value.items():
            _walk_nav(child, str(next_label))


def _read_title(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="ignore")
    front = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if front:
        found = _FRONT_TITLE_RE.search(front.group(1))
        if found:
            return found.group(1).strip().strip("\"'")
    found = _TITLE_RE.search(text)
    if found:
        return found.group(1).strip()
    return path.stem


def _extract_links(text: str):
    text = _COMMENT_RE.sub("", text)

    # checklist 围栏里的 href 也是笔记之间的真实引用
    for block in _CHECKLIST_RE.finditer(text):
        for match in _CHECKLIST_HREF_RE.finditer(block.group(1)):
            value = match.group(1).strip().strip("\"'")
            if value:
                yield value

    text = _FENCE_RE.sub("", text)
    text = _INLINE_CODE_RE.sub("", text)

    refs = {}
    for match in _REF_DEF_RE.finditer(text):
        refs[match.group(1).strip().lower()] = match.group(2).strip()

    for match in _MD_LINK_RE.finditer(text):
        yield match.group(1)
    for match in _HTML_LINK_RE.finditer(text):
        yield match.group(1)
    for match in _REF_LINK_RE.finditer(text):
        key = (match.group(2) or match.group(1)).strip().lower()
        if key in refs:
            yield refs[key]


def _resolve_target(src: str, raw: str) -> str | None:
    raw = html_lib.unescape(raw).strip()
    if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "tel:", "//", "javascript:")):
        return None

    raw = raw.split("#", 1)[0].split("?", 1)[0]
    raw = unquote(raw)
    if not raw:
        return None

    clean = "/" + raw.strip("/")
    if clean in _url_to_src:
        target = _url_to_src[clean]
        return target if target != src else None

    if raw.startswith("/"):
        bases = [raw.lstrip("/")]
    else:
        # Markdown 链接按源文件解析；checklist / 原始 HTML 的 href 按页面 URL 解析
        bases = [posixpath.normpath(posixpath.join(posixpath.dirname(src), raw))]
        page_url = _urls.get(src)
        if page_url:
            page_dir = page_url if page_url.endswith("/") else posixpath.dirname(page_url)
            bases.append(posixpath.normpath(posixpath.join(page_dir, raw)))

    for base in bases:
        base = base.lstrip("./")
        if base.endswith(".html"):
            base = base[:-5]

        if base.endswith(".md"):
            candidates = [base]
        else:
            base = base.rstrip("/")
            candidates = [base + ".md", base + "/index.md"]

        for candidate in candidates:
            if candidate in _titles and candidate != src:
                return candidate
    return None


def _sort_key(src: str):
    return (_nav_order.get(src, 10 ** 6), _titles.get(src, src))


def _relative_url(current_url: str, target_url: str) -> str:
    current = current_url or ""
    if current.endswith("/"):
        current_dir = current.rstrip("/")
    else:
        current_dir = posixpath.dirname(current)
    target = (target_url or "").rstrip("/")
    relative = posixpath.relpath(target, current_dir or ".")
    if target_url.endswith("/"):
        relative += "/"
    return relative


def _render_link(current_url: str, src: str) -> str:
    target_url = _urls.get(src)
    if not target_url:
        return ""
    href = _relative_url(current_url, target_url)
    title = _titles.get(src, src)
    return '<li><a href="' + html_lib.escape(href, quote=True) + '">' + html_lib.escape(title) + "</a></li>"


def _render_backlinks(current_url: str, outgoing: set[str], incoming: set[str]) -> str:
    rows = []
    if outgoing:
        links = "".join(_render_link(current_url, src) for src in sorted(outgoing, key=_sort_key))
        rows.append(
            '<div class="backlinks__row">'
            '<span class="backlinks__label">本文引用</span>'
            '<ul class="backlinks__list">' + links + "</ul>"
            "</div>"
        )
    if incoming:
        links = "".join(_render_link(current_url, src) for src in sorted(incoming, key=_sort_key))
        rows.append(
            '<div class="backlinks__row">'
            '<span class="backlinks__label">被引用</span>'
            '<ul class="backlinks__list">' + links + "</ul>"
            "</div>"
        )
    if not rows:
        return ""
    return (
        '<section class="backlinks" aria-label="相关笔记">'
        '<div class="backlinks__title">相关笔记</div>' +
        "".join(rows) +
        "</section>"
    )


def on_config(config):
    global _docs_dir
    _docs_dir = config["docs_dir"]
    _nav_labels.clear()
    _nav_order.clear()
    for item in config.get("nav") or []:
        if isinstance(item, dict):
            for label, value in item.items():
                _walk_nav(value, str(label))
        elif isinstance(item, str):
            _walk_nav(item, "单页")
    return config


def on_files(files, config):
    global _titles, _urls, _url_to_src, _outgoing, _incoming

    docs = Path(_docs_dir)
    _urls = {file.src_uri: file.url for file in files if file.url}
    _url_to_src = {"/" + url.strip("/"): src for src, url in _urls.items()}

    _titles = {}
    _outgoing = {}
    _incoming = {}

    for file in files:
        src = file.src_uri
        if not src.endswith(".md"):
            continue
        path = docs / src
        if not path.is_file():
            continue
        _titles[src] = _nav_labels.get(src) or _read_title(path)

    for src, path in ((src, docs / src) for src in _titles):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        targets = set()
        for raw in _extract_links(text):
            target = _resolve_target(src, raw)
            if target and target != "index.md":
                targets.add(target)
        _outgoing[src] = targets

    for src, targets in _outgoing.items():
        for target in targets:
            _incoming.setdefault(target, set()).add(src)

    print(f"[backlinks] {len(_outgoing)} 篇笔记 / {sum(len(v) for v in _outgoing.values())} 条内部链接")
    return files


def on_page_context(context, page, config, nav):
    src = page.file.src_uri
    if src == "index.md":
        return context

    outgoing = _outgoing.get(src, set())
    incoming = _incoming.get(src, set())
    if not outgoing and not incoming:
        return context

    current_url = page.file.url or ""
    context["wb_backlinks"] = _render_backlinks(current_url, outgoing, incoming)
    return context
