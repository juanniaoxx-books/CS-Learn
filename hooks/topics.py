#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成首页卡片。

不维护 topics.json：
从 mkdocs.yml 的 nav 顶层结构 + 页面内容推导卡片；
只保留有实际正文的页面，空文件 / TODO 页不会出现在首页。

输出：site/theme/js/data/topics.json（由构建过程生成）
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

_docs_dir = ""
_site_dir = ""
_nav: list = []
_urls: dict[str, str] = {}
_topics: list[dict] = []

_FRONT_RE = re.compile(r"^---\s*\n.*?\n---\s*\n", re.S)
_FENCE_RE = re.compile(r"^\s*```.*?^\s*```\s*$", re.S | re.M)
_STYLE_RE = re.compile(r"<(style|script)\b.*?</\1>", re.S | re.I)
_TAG_RE = re.compile(r"<[^>]+>")
_LINK_RE = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
_CODE_RE = re.compile(r"`([^`]+)`")
_HEAD_RE = re.compile(r"^\s*#{1,6}\s+", re.M)
_DIRECTIVE_RE = re.compile(r"^\s*:{3,}.*$|^\s*!!!.*$", re.M)

_CATE_LABEL = {
    "algorithms": "算法",
    "languages": "编程语言",
    "systems": "系统与体系",
    "network": "计算机网络",
    "cs-diy": "CS 自学",
    "blog": "杂记",
}

_ICON = {
    "algorithms": ("🧮", "rgba(255,179,71,0.15)"),
    "languages": ("📖", "rgba(0,180,255,0.15)"),
    "systems": ("🧠", "rgba(0,255,136,0.15)"),
    "network": ("🌐", "rgba(0,200,200,0.15)"),
    "cs-diy": ("🎓", "rgba(0,212,255,0.15)"),
    "blog": ("✍️", "rgba(179,71,234,0.15)"),
}

_DIFFICULTY = {
    "algorithms": "intermediate",
    "languages": "beginner",
    "systems": "advanced",
    "network": "intermediate",
    "cs-diy": "intermediate",
    "blog": "beginner",
}


def _cate(top_label: str) -> str:
    if "算法" in top_label:
        return "algorithms"
    if "C++" in top_label or "语言" in top_label:
        return "languages"
    if "CS144" in top_label:
        return "network"
    if "CSAPP" in top_label or "CMU" in top_label or "CS162" in top_label:
        return "systems"
    if "大厂" in top_label:
        return "cs-diy"
    return "blog"


def _clean_label(label: str) -> str:
    label = re.sub(r"\s*[（(][^）)]*(?:未开始|ing)[^）)]*[）)]\s*$", "", label)
    return label.strip() or label


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _strip_markdown(text: str) -> str:
    text = _FRONT_RE.sub("", text)
    text = _FENCE_RE.sub("", text)
    text = _STYLE_RE.sub(" ", text)
    text = _TAG_RE.sub(" ", text)
    text = _LINK_RE.sub(r"\1", text)
    text = _CODE_RE.sub(r"\1", text)
    text = re.sub(r"\*\*([^*\n]+)\*\*", r"\1", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", text)
    text = re.sub(r"__([^_\n]+)__", r"\1", text)
    text = re.sub(r"\{\+\+(.*?)\+\+\}", r"\1", text)
    text = re.sub(r"\{[^}\n]*\}", "", text)
    text = _HEAD_RE.sub("", text, count=0)
    text = _DIRECTIVE_RE.sub("", text)
    text = re.sub(r"^\s*[>|]\s*", "", text, flags=re.M)
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.M)
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return re.sub(r"[ \t]+", " ", text).strip()


def _intro(path: Path, fallback: str) -> str:
    plain = _strip_markdown(_read(path))
    for para in re.split(r"\n\s*\n", plain):
        para = re.sub(r"\s+", " ", para).strip()
        if len(para) < 12:
            continue
        if "|" in para or ":---" in para:
            continue
        if para.startswith(("原文", "目录", "导航", "本章", "/*", "[data-md", "@media")):
            continue
        return para[:160].rstrip("，,。. ") + ("…" if len(para) > 160 else "")
    return fallback


def _has_content(path: Path) -> bool:
    plain = _strip_markdown(_read(path))
    return len(re.findall(r"[\u4e00-\u9fffA-Za-z]", plain)) >= 20


def _url(src: str) -> str:
    url = _urls.get(src)
    if not url:
        return ""
    return "/" + url.strip("/") + ("/" if url.endswith("/") else "")


def _items(value: list) -> tuple[list[tuple[str, str]], list[tuple[str, list]]]:
    pages = []
    sections = []
    for item in value:
        if isinstance(item, str):
            pages.append((Path(item).stem, item))
        elif isinstance(item, dict):
            for label, sub in item.items():
                if isinstance(sub, str):
                    pages.append((str(label), sub))
                elif isinstance(sub, list):
                    sections.append((str(label), sub))
    return pages, sections


def _all_pages(items: list) -> list[str]:
    pages, sections = _items(items)
    out = [path for _, path in pages]
    for _, child in sections:
        out.extend(_all_pages(child))
    return out


def _first_source(paths: list[str]) -> str:
    for path in paths:
        candidate = Path(_docs_dir) / path
        if candidate.is_file() and _has_content(candidate):
            return path
    return ""


def _add_card(title: str, top_label: str, src: str) -> None:
    if not src:
        return
    link = _url(src)
    if not link:
        return
    path = Path(_docs_dir) / src
    cate = _cate(top_label)
    icon, icon_bg = _ICON[cate]
    intro = _intro(path, f"{title} 的学习笔记与资料整理。")
    _topics.append({
        "cate": cate,
        "title": _clean_label(title),
        "icon": icon,
        "iconBg": icon_bg,
        "desc": f"{_CATE_LABEL[cate]} · 笔记",
        "intro": intro,
        "difficulty": _DIFFICULTY[cate],
        "books": 1,
        "link": link,
        "ready": True,
    })


def _build(docs: Path) -> list[dict]:
    _topics.clear()
    for top in _nav:
        if not isinstance(top, dict):
            continue
        for top_label, value in top.items():
            if not isinstance(value, list):
                continue
            if top_label in ("首页", "站点说明"):
                continue
            direct, sections = _items(value)
            if direct:
                if not sections and len(direct) > 1:
                    # 杂记：nav 下直接列页面，一页一张卡
                    for page_label, src in direct:
                        candidate = _first_source([src])
                        if candidate:
                            _add_card(page_label, top_label, candidate)
                else:
                    # 课程组：一张卡指向导读页；子章节不拆卡
                    candidate = _first_source([src for _, src in direct])
                    if not candidate:
                        candidate = _first_source(_all_pages(value))
                    _add_card(top_label, top_label, candidate)
            elif sections:
                for section_label, section_items in sections:
                    candidate = _first_source(_all_pages(section_items))
                    _add_card(section_label, top_label, candidate)
    return _topics


def on_config(config):
    global _docs_dir, _site_dir, _nav
    _docs_dir = config["docs_dir"]
    _site_dir = config["site_dir"]
    _nav = config.get("nav") or []
    return config


def on_files(files, config):
    global _urls, _topics
    _urls = {file.src_uri: file.url for file in files if getattr(file, "url", None)}
    _topics = _build(Path(_docs_dir))
    print(f"[topics] {len(_topics)} 张卡片（自动从 nav + 正文生成）")
    return files


def on_post_build(config):
    target = Path(_site_dir) / "theme" / "js" / "data" / "topics.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(_topics, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
