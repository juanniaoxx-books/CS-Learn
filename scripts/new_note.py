#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新建一篇笔记：生成带 frontmatter 的 Markdown，并把它插进 mkdocs.yml 的 nav。

用法：

    python scripts/new_note.py systems/CMU15-445-DataSystem/L4.md \
        --title "L4 · 索引结构" \
        --nav "CMU 15-445 数据库系统" \
        --tags CMU15-445,数据库

    # 只生成文件，不动 nav
    python scripts/new_note.py blog/某篇.md --title "某篇" --no-nav

设计取舍
--------
MkDocs 的 nav 是手写的 YAML，PyYAML 读进来再 dump 会把注释、空行、缩进全毁掉。
所以这里做**文本插入**：找到父级标题行，在它最后一个子项后面追加一行。
只改这一行，其余原样保留。
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
CONFIG = ROOT / "mkdocs.yml"

TEMPLATE = """---
title: {title}
date: {date}
status: {status}
tags: [{tags}]
---
# {title}

!!! note "先写结论"
    一句话说清这篇要解决什么问题。写完把 frontmatter 里的 `status` 从 `draft` 改成 `done`。
"""


def yaml_scalar(value: str) -> str:
    """只在必要的时候给 YAML 标量加引号，保持和现有 nav 一致的观感。"""
    if not value:
        return '""'
    if re.search(r'[:#\[\]{}&*!|>\'"%@`]', value) or value[0] in "-? ":
        return '"' + value.replace('"', '\\"') + '"'
    return value


def insert_nav(config_path: Path, parent: str, title: str, rel_path: str, dry_run: bool) -> str:
    text = config_path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)

    pattern = re.compile(r"^(\s*)-\s*" + re.escape(parent) + r"\s*:\s*$")
    parent_index = None
    parent_indent = 0
    for i, line in enumerate(lines):
        match = pattern.match(line.rstrip("\n"))
        if match:
            parent_index = i
            parent_indent = len(match.group(1))
            break

    if parent_index is None:
        raise SystemExit(f'nav 里找不到父级「{parent}」，请先确认 mkdocs.yml 里的写法')

    # 往下扫到同级或更浅的下一个条目，记下最后一个子项的位置
    last_child = None
    cursor = parent_index + 1
    while cursor < len(lines):
        raw = lines[cursor]
        stripped = raw.strip()
        if not stripped:
            cursor += 1
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if indent <= parent_indent:
            break
        if stripped.startswith("- "):
            last_child = cursor
        cursor += 1

    if last_child is None:
        raise SystemExit(
            f'「{parent}」在 nav 里没有子项，无法自动插入；请手动添加：\n'
            f'  - {title}: {rel_path}'
        )

    entry = " " * (parent_indent + 4) + "- " + yaml_scalar(title) + ": " + rel_path + "\n"
    insert_at = last_child + 1

    if dry_run:
        return entry.rstrip("\n")

    lines.insert(insert_at, entry)
    config_path.write_text("".join(lines), encoding="utf-8")
    return entry.rstrip("\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="新建笔记并插入 nav")
    parser.add_argument("path", help="相对 docs/ 的路径，如 systems/CMU15-445-DataSystem/L4.md")
    parser.add_argument("--title", required=True, help="页面标题")
    parser.add_argument("--nav", help="父级 nav 标题；不填则不改 nav")
    parser.add_argument("--no-nav", action="store_true", help="明确不插入 nav")
    parser.add_argument("--tags", default="", help="逗号分隔，如 CMU15-445,数据库")
    parser.add_argument("--status", default="draft", choices=["draft", "wip", "done"])
    parser.add_argument("--force", action="store_true", help="覆盖已存在的文件")
    parser.add_argument("--dry-run", action="store_true", help="只打印将要插入的 nav 行")
    parser.add_argument("--config", default=str(CONFIG), help=argparse.SUPPRESS)
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    rel = args.path.replace("\\", "/").lstrip("/")
    if not rel.endswith(".md"):
        rel += ".md"

    target = (DOCS_DIR / rel).resolve()
    if DOCS_DIR.resolve() not in target.parents:
        print("路径必须位于 docs/ 内", file=sys.stderr)
        return 1

    if target.exists() and not args.force:
        print(f"文件已存在：{target}（要覆盖请加 --force）", file=sys.stderr)
        return 1

    if not args.no_nav and not args.nav:
        print("没有给 --nav，也没有 --no-nav：只生成文件，nav 需要手动加", file=sys.stderr)

    tags = ", ".join(tag.strip() for tag in args.tags.split(",") if tag.strip())
    body = TEMPLATE.format(
        title=args.title,
        date=dt.date.today().isoformat(),
        status=args.status,
        tags=tags,
    )

    if args.dry_run:
        print("会创建：", target)
        if args.nav:
            print("会插入 nav：", insert_nav(Path(args.config), args.nav, args.title, rel, dry_run=True))
        return 0

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body, encoding="utf-8")
    print(f"已创建：{target.relative_to(ROOT)}")

    if args.nav:
        entry = insert_nav(Path(args.config), args.nav, args.title, rel, dry_run=False)
        print(f"已插入 nav：{entry.strip()}")
    elif not args.no_nav:
        print("提醒：记得把这篇加进 mkdocs.yml 的 nav，或运行 scripts/check_nav.py 检查")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
