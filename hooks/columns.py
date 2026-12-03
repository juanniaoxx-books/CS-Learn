#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
左右分栏 · 构建期钩子。

写法：

    :::columns
    左栏内容（Markdown）

    |||

    右栏内容（Markdown）
    :::

三栏就再加一个 |||；开口处可以带比例，如 :::columns 2:1。

实现上只做一件事：把内容包成带 markdown="1" 的 div，交给
md_in_html 递归解析。因此栏内可以正常写图片、代码块、列表、提示框。

注意：查找结束 ::: 和 ||| 时会跳过代码围栏，所以可以在左栏代码块里
展示 :::columns / ||| 的示例，不会把文档自己的语法提前闭合。
"""

from __future__ import annotations

import re

from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor
from mkdocs.exceptions import Abort

__all__ = ["on_config", "on_page_markdown"]

_current_page = ""

_START_RE = re.compile(
    r"^(?P<indent>[ \t]*):::columns(?:[ \t]+(?P<ratio>[0-9]+(?::[0-9]+)+))?[ \t]*$"
)
_SEP_RE = re.compile(r"^[ \t]*\|\|\|[ \t]*$")


class _SpecError(Abort):
    """分栏写错时让 mkdocs build --strict 直接失败。"""


def _where() -> str:
    return f"{_current_page}: " if _current_page else ""


def _is_fence(line: str) -> bool:
    stripped = line.lstrip()
    return stripped.startswith("~~~") or stripped.startswith(chr(96) * 3)


def _split_body(body: list[str], where: str) -> list[str]:
    parts = []
    current = []
    in_fence = False

    for line in body:
        if _is_fence(line):
            in_fence = not in_fence
            current.append(line)
            continue

        if not in_fence and _SEP_RE.match(line):
            parts.append("\n".join(current).strip("\n"))
            current = []
            continue

        if not in_fence and _START_RE.match(line):
            raise _SpecError(f"{where}columns 不能嵌套")

        current.append(line)

    parts.append("\n".join(current).strip("\n"))
    return [part for part in parts if part.strip()]


def _render_block(indent: str, ratio: str, body: list[str]) -> list[str]:
    parts = _split_body(body, _where())
    if len(parts) < 2:
        raise _SpecError(f"{_where()}columns 至少要有两栏（用单独一行 ||| 分隔）")
    if len(parts) > 4:
        raise _SpecError(f"{_where()}columns 最多支持四栏，收到 {len(parts)} 栏")

    style = ""
    if ratio:
        numbers = ratio.split(":")
        if len(numbers) != len(parts):
            raise _SpecError(
                f"{_where()}columns 比例 {ratio!r} 有 {len(numbers)} 段，"
                f"但内容分成了 {len(parts)} 栏"
            )
        style = ' style="grid-template-columns:' + " ".join(f"{n}fr" for n in numbers) + '"'

    out = [indent + f'<div class="columns" data-cols="{len(parts)}"{style} markdown="1">']
    for part in parts:
        out.append(indent + '<div class="columns__col" markdown="1">')
        out.append("")
        out.extend(part.split("\n"))
        out.append("")
        out.append(indent + "</div>")
    out.append(indent + "</div>")
    return out


class _ColumnsPreprocessor(Preprocessor):
    def run(self, lines):
        if not any(":::columns" in line for line in lines):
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
            ratio = match.group("ratio")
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
                raise _SpecError(f"{_where()}columns 缺少结束的 :::")

            out.extend(_render_block(indent, ratio, body))
            i = j + 1

        return out


class _ColumnsExtension(Extension):
    def extendMarkdown(self, md):
        md.preprocessors.register(_ColumnsPreprocessor(md), "site_columns", 100)
        md.registerExtension(self)


def on_config(config):
    config["markdown_extensions"].append(_ColumnsExtension())
    return config


def on_page_markdown(markdown, page, config, files):
    global _current_page
    _current_page = page.file.src_uri
    return markdown
