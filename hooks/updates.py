#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
首页卡片「最近更新」数据。

难点：topics.json 里的 link 往往指向课程的导读页（nav 页），
而真正在更新的是它下面的 L1/L2/L3、Project 等笔记。
所以这里不直接取 link 指向文件的 mtime，而是：

1. 找到 link 对应的源文件；
2. 把该文件所在目录 / 同名目录 / nav 父组下的所有页面都算作相关笔记；
3. 取这些笔记里最新的 mtime，并记录最新那篇的标题和链接。

构建后写入 site/theme/js/data/updates.json，首页读取后按更新时间排序。
"""

from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

_docs_dir = ""
_site_dir = ""
_nav: list = []
_src_urls: dict[str, str] = {}
_url_to_src: dict[str, str] = {}

_TITLE_RE = re.compile(r"^#\s+(.+)$", re.M)
_FRONT_TITLE_RE = re.compile(r"^title:\s*(.+)$", re.M)


def _norm(url: str) -> str:
    return "/" + url.strip("/")


def _build_page_groups(nav):
    roots = []
    page_group = {}
    page_labels = {}

    def walk(items, parent):
        for item in items:
            if isinstance(item, dict):
                for label, value in item.items():
                    if isinstance(value, list):
                        group = {
                            "label": str(label),
                            "children": [],
                            "pages": [],
                            "parent": parent,
                        }
                        if parent is None:
                            roots.append(group)
                        else:
                            parent["children"].append(group)
                        walk(value, group)
                    elif isinstance(value, str):
                        if parent is not None:
                            parent["pages"].append(value)
                        page_group.setdefault(value, parent)
                        page_labels[value] = str(label)
            elif isinstance(item, str) and parent is not None:
                parent["pages"].append(item)

    walk(nav, None)

    def collect(group):
        pages = set(group["pages"])
        for child in group["children"]:
            pages |= collect(child)
        group["all_pages"] = pages
        return pages

    for root in roots:
        collect(root)

    return page_group, page_labels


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


def _resolve(link: str, docs: Path):
    norm = _norm(link.split("#", 1)[0].split("?", 1)[0])
    if norm.endswith(".html"):
        norm = norm[:-5]

    src = _url_to_src.get(norm)
    if src:
        return src, norm

    path = norm.strip("/")
    for candidate in (path + ".md", path + "/index.md"):
        if (docs / candidate).is_file():
            return candidate, norm
    return None, norm


def _related_files(src: str, norm: str, docs: Path, page_group: dict) -> set[str]:
    related = {src}

    base = norm.strip("/")
    directory = docs / base
    if directory.is_dir():
        related |= {p.relative_to(docs).as_posix() for p in directory.rglob("*.md")}

    stem_dir = docs / Path(src).with_suffix("")
    if stem_dir.is_dir():
        related |= {p.relative_to(docs).as_posix() for p in stem_dir.rglob("*.md")}

    parent = page_group.get(src)
    if parent and parent["children"]:
        related |= parent["all_pages"]
        # 课程根目录下即使有还没进 nav 的新笔记，也算进更新时间
        parent_dir = docs / Path(src).parent
        if parent_dir.is_dir():
            related |= {p.relative_to(docs).as_posix() for p in parent_dir.rglob("*.md")}

    return {rel for rel in related if rel.endswith(".md") and (docs / rel).is_file()}


def _build_updates(docs: Path) -> dict:
    topics_path = Path(_site_dir) / "theme" / "js" / "data" / "topics.json"
    if not topics_path.is_file():
        topics_path = docs / "theme" / "js" / "data" / "topics.json"
    if not topics_path.is_file():
        return {}

    topics = json.loads(topics_path.read_text(encoding="utf-8"))
    page_group, page_labels = _build_page_groups(_nav)
    items = {}

    for topic in topics:
        link = topic.get("link")
        if not isinstance(link, str) or not link:
            continue

        src, norm = _resolve(link, docs)
        if not src:
            continue

        related = _related_files(src, norm, docs, page_group)
        if not related:
            continue

        non_empty = [rel for rel in related if (docs / rel).stat().st_size > 0]
        candidates = non_empty or list(related)
        latest_src = max(candidates, key=lambda rel: (docs / rel).stat().st_mtime)
        latest_path = docs / latest_src
        latest_mtime = latest_path.stat().st_mtime

        latest_url = _src_urls.get(latest_src)
        if latest_url:
            latest_url = "/" + latest_url.lstrip("/")
        else:
            latest_url = link

        items[link] = {
            "updated": dt.datetime.fromtimestamp(latest_mtime).strftime("%Y-%m-%d"),
            "ts": int(latest_mtime),
            "latestUrl": latest_url,
            "latestTitle": page_labels.get(latest_src) or _read_title(latest_path),
            "count": len(related),
        }

    return items


def on_config(config):
    global _docs_dir, _site_dir, _nav
    _docs_dir = config["docs_dir"]
    _site_dir = config["site_dir"]
    _nav = config.get("nav") or []
    return config


def on_files(files, config):
    global _src_urls, _url_to_src
    _src_urls = {file.src_uri: file.url for file in files if file.url}
    _url_to_src = {_norm(url): src for src, url in _src_urls.items()}
    return files


def on_post_build(config):
    items = _build_updates(Path(_docs_dir))
    target = Path(_site_dir) / "theme" / "js" / "data" / "updates.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(
            {
                "generated": dt.datetime.now().isoformat(timespec="seconds"),
                "items": items,
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    print(f"[updates] {len(items)} 个条目")
