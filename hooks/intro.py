#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导读 / 资源卡 · 构建期钩子。

写法：

    :::intro
    **前置知识**：了解基本的 SQL 语法

    **课程资料**：[PPT](...) ｜ [Note](...)
    :::

放在标题之后、正文之前，渲染成一张轻量的「导读」卡片。
用 md_in_html 解析卡内 Markdown，所以链接、列表、行内代码都正常。
"""

from __future__ import annotations

import re

from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor
from mkdocs.exceptions import Abort

__all__ = ["on_config", "on_page_markdown"]

_current_page = ""

_FENCE_RE = re.compile(
    r"(?m)^(?P<indent>[ \t]*):::intro[ \t]*\r?\n"
    r"(?P<body>.*?)"
    r"^(?P=indent):::[ \t]*\r?$",
    re.S,
)


class _SpecError(Abort):
    pass


def _where() -> str:
    return f"{_current_page}: " if _current_page else ""


def _fence_mask(lines: list[str]) -> list[bool]:
    mask = []
    in_fence = False
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            mask.append(True)
        else:
            mask.append(in_fence)
    return mask


def _render(match: re.Match) -> str:
    body = match.group("body").strip("\n")
    if not body.strip():
        raise _SpecError(f"{_where()}intro 是空的")

    indent = match.group("indent")
    return (
        indent
        + '<aside class="note-intro" markdown="1">\n\n'
        + body
        + "\n\n</aside>"
    )


class _IntroPreprocessor(Preprocessor):
    def run(self, lines):
        text = "\n".join(lines)
        if ":::intro" not in text:
            return lines

        mask = _fence_mask(text.split("\n"))
        for match in reversed(list(_FENCE_RE.finditer(text))):
            line_index = text.count("\n", 0, match.start())
            if line_index < len(mask) and mask[line_index]:
                continue
            text = text[: match.start()] + _render(match) + text[match.end():]

        return text.split("\n")


class _IntroExtension(Extension):
    def extendMarkdown(self, md):
        md.preprocessors.register(_IntroPreprocessor(md), "site_intro", 100)
        md.registerExtension(self)


def on_config(config):
    config["markdown_extensions"].append(_IntroExtension())
    return config


def on_page_markdown(markdown, page, config, files):
    global _current_page
    _current_page = page.file.src_uri
    return markdown
