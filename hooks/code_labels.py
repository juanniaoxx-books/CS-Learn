#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""隐藏无语言代码块的 Text Only 标签。"""

from __future__ import annotations

import re

_TEXT_ONLY = re.compile(
    r'<div class="highlight"><span class="filename">Text Only</span>'
)


def on_page_content(html, page, config, files):
    return _TEXT_ONLY.sub(
        '<div class="highlight highlight--text-only">',
        html,
    )
