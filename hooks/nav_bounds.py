#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把页脚「上一篇 / 下一篇」限制在同一个一级导航目录内。

Material 默认按整棵 nav 顺序串起来，于是 CMU 15-445 的最后一页
下一篇会跳到 CS162。这里在渲染前把跨一级目录的 previous/next 置空，
页脚就只保留同目录内的上下篇。
"""

from __future__ import annotations

_group_of: dict[str, str] = {}


def _collect_pages(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from _collect_pages(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _collect_pages(item)


def _build_group_map(nav) -> dict[str, str]:
    mapping = {}
    for item in nav or []:
        if isinstance(item, dict):
            for label, value in item.items():
                for src in _collect_pages(value):
                    mapping.setdefault(src, str(label))
        elif isinstance(item, str):
            mapping.setdefault(item, "单页")
    return mapping


def on_config(config):
    global _group_of
    _group_of = _build_group_map(config.get("nav"))
    return config


def on_page_context(context, page, config, nav):
    group = _group_of.get(page.file.src_uri)

    previous = page.previous_page
    if previous is not None and (group is None or _group_of.get(previous.file.src_uri) != group):
        page.previous_page = None

    following = page.next_page
    if following is not None and (group is None or _group_of.get(following.file.src_uri) != group):
        page.next_page = None

    return context
