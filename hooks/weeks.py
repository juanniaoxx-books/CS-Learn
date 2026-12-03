#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
周计划 · 构建期钩子。

写法：

    :::weeks
    ### WEEK 1 · 关系模型
    Day 1-7 · 验收：...

    | 日期 | 讲次 | 学习内容 | 产出 |
    | --- | --- | --- | --- |
    | 第1天 | L0 | ... | ... |
    |||
    ### WEEK 2 · 存储引擎
    ...
    :::

每个 ||| 一段，每段第一行标题作为周标签；只显示一周，左右箭头/标签切换。
"""

from __future__ import annotations

import html
import re

import markdown as markdown_lib
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor
from mkdocs.exceptions import Abort

__all__ = ["on_config", "on_page_markdown"]

_current_page = ""
_counter = 0

_START_RE = re.compile(r"^(?P<indent>[ \t]*):::weeks[ \t]*$")
_SEP_RE = re.compile(r"^[ \t]*\|\|\|[ \t]*$")
_HEAD_RE = re.compile(r"^[ \t]*#{1,6}[ \t]+(.+?)[ \t]*$")
_SHORT_RE = re.compile(r"^(WEEK\s*\d+|W\d+|阶段\s*\d+|第\s*\d+\s*周)", re.I)


def _is_fence(line: str) -> bool:
    stripped = line.lstrip()
    return stripped.startswith("~~~") or stripped.startswith(chr(96) * 3)


def _where() -> str:
    return f"{_current_page}: " if _current_page else ""


def _render_markdown(text: str) -> str:
    if not text.strip():
        return ""
    parser = markdown_lib.Markdown(extensions=["tables", "attr_list", "fenced_code"])
    return parser.convert(text)


def _short_label(title: str, index: int) -> str:
    match = _SHORT_RE.match(title)
    if match:
        return match.group(1).replace(" ", " ").upper()
    return title if len(title) <= 12 else title[:12] + "…"


def _render_block(indent: str, body: list[str]) -> list[str]:
    global _counter

    parts = []
    current = []
    in_fence = False
    for line in body:
        if _is_fence(line):
            in_fence = not in_fence
            current.append(line)
            continue
        if not in_fence and _SEP_RE.match(line):
            parts.append(current)
            current = []
            continue
        if not in_fence and _START_RE.match(line):
            raise Abort(f"{_where()}weeks 不能嵌套")
        current.append(line)
    parts.append(current)
    parts = [part for part in parts if any(line.strip() for line in part)]
    if not parts:
        raise Abort(f"{_where()}weeks 至少需要一周")

    block_id = _counter
    _counter += 1

    weeks = []
    for index, raw_lines in enumerate(parts):
        lines = list(raw_lines)
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()

        title = f"第 {index + 1} 周"
        if lines and _HEAD_RE.match(lines[0]):
            title = _HEAD_RE.match(lines[0]).group(1).strip()
            lines = lines[1:]
            while lines and not lines[0].strip():
                lines.pop(0)

        body_text = "\n".join(lines).strip("\n")
        weeks.append({
            "title": title,
            "label": _short_label(title, index),
            "body": body_text,
        })

    tabs = []
    panels = []
    for index, week in enumerate(weeks):
        tab_id = f"weeks-{block_id}-{index}-tab"
        panel_id = f"weeks-{block_id}-{index}-panel"
        active = " is-active" if index == 0 else ""
        selected = "true" if index == 0 else "false"
        tabs.append(
            f'<button type="button" class="weeks__tab{active}" id="{tab_id}" '
            f'data-week-tab="{index}" role="tab" aria-selected="{selected}" '
            f'aria-controls="{panel_id}" tabindex="{0 if index == 0 else -1}">'
            f"{html.escape(week['label'])}</button>"
        )
        panels.append(
            f'<div class="weeks__panel{active}" id="{panel_id}" '
            f'data-week-panel="{index}" role="tabpanel" aria-labelledby="{tab_id}">'
            f'<div class="weeks__title">{html.escape(week["title"])}</div>'
            + _render_markdown(week["body"])
            + "</div>"
        )

    count = len(weeks)
    return [
        indent + '<div class="weeks" data-weeks>',
        indent + '<div class="weeks__bar">',
        indent + '<button type="button" class="weeks__nav" data-week-prev aria-label="上一周" title="上一周">←</button>',
        indent + '<div class="weeks__tabs" role="tablist" aria-label="周计划">',
        indent + "".join(tabs),
        indent + "</div>",
        indent + '<button type="button" class="weeks__nav" data-week-next aria-label="下一周" title="下一周">→</button>',
        indent + f'<span class="weeks__count" data-week-count aria-live="polite">1 / {count}</span>',
        indent + "</div>",
        indent + '<div class="weeks__panels">',
        indent + "",
        indent + ("\n" + indent).join(panels),
        indent + "",
        indent + "</div>",
        indent + "</div>",
    ]


class _WeeksPreprocessor(Preprocessor):
    def run(self, lines):
        if not any(":::weeks" in line for line in lines):
            return lines

        out = []
        i = 0
        in_fence = False
        while i < len(lines):
            line = lines[i]

            if _is_fence(line):
                in_fence = not in_fence
                out.append(line)
                i += 1
                continue

            match = None if in_fence else _START_RE.match(line)
            if not match:
                out.append(line)
                i += 1
                continue

            indent = match.group("indent")
            body = []
            j = i + 1
            body_fence = False
            closed = False
            while j < len(lines):
                current = lines[j]
                if _is_fence(current):
                    body_fence = not body_fence
                    body.append(current)
                    j += 1
                    continue
                if not body_fence and current.rstrip() == indent + ":::":
                    closed = True
                    break
                body.append(current)
                j += 1

            if not closed:
                raise Abort(f"{_where()}weeks 缺少结束的 :::")

            out.extend(_render_block(indent, body))
            i = j + 1

        return out


class _WeeksExtension(Extension):
    def extendMarkdown(self, md):
        md.preprocessors.register(_WeeksPreprocessor(md), "site_weeks", 100)
        md.registerExtension(self)


def on_config(config):
    config["markdown_extensions"].append(_WeeksExtension())
    return config


def on_page_markdown(markdown, page, config, files):
    global _current_page, _counter
    _current_page = page.file.src_uri
    _counter = 0
    return markdown
