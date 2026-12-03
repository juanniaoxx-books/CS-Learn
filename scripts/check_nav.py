#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查 docs/ 下的 Markdown 是否都进了 nav（或明确写在 not_in_nav / exclude_docs）。

新建笔记最容易漏的一步就是改 nav——漏了就变成"孤儿页"，只能靠搜索找到。
本地跑：

    python scripts/check_nav.py

CI 里会作为构建前的一步；有遗漏就退出码 1。
"""

from __future__ import annotations

import fnmatch
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "mkdocs.yml"


class _Loader(yaml.SafeLoader):
    """忽略 mkdocs.yml 里的 !!python/name: 标签（emoji 扩展用）。"""


_Loader.add_multi_constructor(
    "tag:yaml.org,2002:python/name:",
    lambda loader, suffix, node: None,
)


def flatten_nav(items, out: set[str]) -> None:
    if items is None:
        return
    if isinstance(items, str):
        out.add(items.replace("\\", "/").lstrip("/"))
        return
    if isinstance(items, dict):
        for value in items.values():
            flatten_nav(value, out)
        return
    for item in items:
        flatten_nav(item, out)


def config_paths(raw, field: str) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        return [str(x).strip() for x in raw if str(x).strip()]
    return [line.strip() for line in str(raw).splitlines() if line.strip() and not line.strip().startswith("#")]


def is_excluded(rel: str, patterns: list[str]) -> bool:
    for pattern in patterns:
        pattern = pattern.rstrip("/")
        if rel == pattern or rel.startswith(pattern + "/"):
            return True
        if fnmatch.fnmatch(rel, pattern) or fnmatch.fnmatch(rel, pattern + "/**"):
            return True
    return False


def main() -> int:
    config = yaml.load(CONFIG.read_text(encoding="utf-8"), Loader=_Loader)
    docs_dir = (ROOT / config.get("docs_dir", "docs")).resolve()

    nav_paths: set[str] = set()
    flatten_nav(config.get("nav"), nav_paths)

    acknowledged = set(config_paths(config.get("not_in_nav"), "not_in_nav"))
    excluded = config_paths(config.get("exclude_docs"), "exclude_docs")

    missing: list[str] = []
    for path in sorted(docs_dir.rglob("*.md")):
        rel = path.relative_to(docs_dir).as_posix()
        if rel.startswith("."):
            continue
        if is_excluded(rel, excluded):
            continue
        if rel in nav_paths or rel in acknowledged:
            continue
        missing.append(rel)

    if not missing:
        print(f"✅ nav 覆盖检查通过（{len(nav_paths)} 个页面）")
        return 0

    print(f"❌ 有 {len(missing)} 个页面不在 nav，也不会被 not_in_nav 放行：")
    for rel in missing:
        print(f"  - {rel}")
    print()
    print("处理方式（三选一）：")
    print("  1. 用 scripts/new_note.py 创建时带 --nav，会自动插入")
    print("  2. 手动加进 mkdocs.yml 的 nav")
    print("  3. 确实不想进侧栏（草稿/工具页），加到 not_in_nav")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
