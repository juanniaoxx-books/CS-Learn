#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可勾选清单 · 构建期钩子。

把

    ```checklist
    title: 第 1 章 · 基础算法
    icon: 📚
    items:
      - text: 1.1 快速排序 · S
        href: ../acwing-basic/01_Basic_Algorithms/#quick-sort
        status: todo
      - text: 1.2 归并排序 · S
        status: done
    ```

渲染成现有 `collapsible` 组件所需的 HTML，运行期由
theme/js/components/checklist.js 接管点击与 localStorage。

只支持扁平的条目列表；带子分组的复杂折叠块仍用 HTML。
"""

from __future__ import annotations

import html
import re
import textwrap

import yaml
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor
from mkdocs.exceptions import Abort

__all__ = ["on_config", "on_page_markdown"]

_current_page = ""

_FENCE_RE = re.compile(
    r"(?m)^(?P<indent>[ \t]*)```checklist[ \t]*\r?\n"
    r"(?P<body>.*?)"
    r"^(?P=indent)```[ \t]*\r?$",
    re.S,
)

_STATUS = {
    "todo": ("❌", "item-badge-incomplete"),
    "done": ("✅", "item-badge-complete"),
}


class _SpecError(Abort):
    """清单写错时直接让 mkdocs build --strict 失败。"""


def _where() -> str:
    return f"{_current_page}: " if _current_page else ""


def _render(raw) -> str:
    if not isinstance(raw, dict):
        raise _SpecError(f"{_where()}checklist 块必须是 YAML 映射")

    title = str(raw.get("title") or "").strip()
    if not title:
        raise _SpecError(f"{_where()}checklist 缺少 title")

    icon = str(raw.get("icon") or "📚")
    items = raw.get("items")
    if not isinstance(items, list) or not items:
        raise _SpecError(f"{_where()}checklist 的 items 必须是非空列表")

    rows = []
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise _SpecError(f"{_where()}第 {index} 个 item 必须是映射")

        text = str(item.get("text") or "").strip()
        if not text:
            raise _SpecError(f"{_where()}第 {index} 个 item 缺少 text")

        status = str(item.get("status") or "todo")
        if status not in _STATUS:
            raise _SpecError(
                f"{_where()}第 {index} 个 item 的 status={status!r}，只能是 todo / done"
            )
        badge, badge_class = _STATUS[status]

        href = item.get("href")
        classes = "collapsible-item" + ("" if href else " is-planned")
        href_attr = f' href="{html.escape(str(href), quote=True)}"' if href else ""
        item_icon = html.escape(str(item.get("icon") or "📖"))

        rows.append(
            f'<a{href_attr} class="{classes}">'
            f'<span><span class="item-icon">{item_icon}</span>{html.escape(text)}</span>'
            f'<span class="item-badge {badge_class}">{badge}</span>'
            "</a>"
        )

    count = str(raw.get("count") or len(items))
    return (
        '<div class="collapsible" data-checklist>'
        '<div class="collapsible-header"><strong>'
        f'<span class="collapsible-icon">{html.escape(icon)}</span>'
        f"{html.escape(title)}"
        f'<span class="collapsible-count">({html.escape(count)})</span>'
        "</strong>"
        '<span class="collapsible-toggle"><span>展开</span>'
        '<span class="toggle-icon">▼</span></span></div>'
        '<div class="collapsible-content">' + "".join(rows) + "</div></div>"
    )


class _ChecklistPreprocessor(Preprocessor):
    def run(self, lines):
        text = "\n".join(lines)
        if "```checklist" not in text:
            return lines

        def replace(match: re.Match) -> str:
            body = textwrap.dedent(match.group("body"))
            try:
                raw = yaml.safe_load(body)
            except yaml.YAMLError as exc:
                raise _SpecError(f"{_where()}checklist 的 YAML 解析失败：{exc}") from None
            return match.group("indent") + _render(raw)

        return _FENCE_RE.sub(replace, text).split("\n")


class _ChecklistExtension(Extension):
    def extendMarkdown(self, md):
        md.preprocessors.register(_ChecklistPreprocessor(md), "site_checklist", 100)
        md.registerExtension(self)


def on_config(config):
    config["markdown_extensions"].append(_ChecklistExtension())
    return config


def on_page_markdown(markdown, page, config, files):
    global _current_page
    _current_page = page.file.src_uri
    return markdown
