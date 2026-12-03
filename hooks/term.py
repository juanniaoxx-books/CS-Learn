#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
关键字语法 · Markdown 扩展。

在正文里写：

    [[epoll]]
    [[epoll|Linux 的事件通知机制]]

渲染成 <span class="term">epoll</span>；带竖线的部分作为 title，
鼠标悬停可以看到解释。

只处理正文，反引号里的代码和围栏代码不受影响（InlineProcessor 的
作用范围本来就不含 code span）。
"""

from __future__ import annotations

import re
from xml.etree import ElementTree as etree

from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor

__all__ = ["on_config"]

# [[关键字]] 或 [[关键字|说明]]；不允许换行，长度设上限防止误匹配整段
_TERM_RE = r"\[\[(?!\[)([^\[\]\n|]{1,80}?)(?:\|([^\[\]\n]{1,200}?))?\]\]"


class _TermInlineProcessor(InlineProcessor):
    def handleMatch(self, m, data):
        label = m.group(1).strip()
        if not label:
            return None, m.start(0), m.end(0)

        el = etree.Element("span")
        el.set("class", "term")
        el.text = label

        tip = (m.group(2) or "").strip()
        if tip:
            el.set("title", tip)
            el.set("tabindex", "0")

        return el, m.start(0), m.end(0)


class _TermExtension(Extension):
    def extendMarkdown(self, md):
        # 175：排在反引号 / 转义之后，链接之前
        md.inlinePatterns.register(_TermInlineProcessor(_TERM_RE, md), "site_term", 175)
        md.registerExtension(self)


def on_config(config):
    config["markdown_extensions"].append(_TermExtension())
    return config
