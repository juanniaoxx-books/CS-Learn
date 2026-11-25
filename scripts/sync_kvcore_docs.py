#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 kvcore 项目仓库里的六份文档同步进 mkdocs 站点（保留单一事实来源）。

用法:
    python3 scripts/sync_kvcore_docs.py
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "Code/kvcore/docs/大厂面试/项目/kvcore"
DST = ROOT / "docs/大厂面试/项目/kvcore"
NAMES = [
    "WHY.md",
    "ARCHITECTURE.md",
    "ROADMAP.md",
    "CODE_STYLE.md",
    "TESTING.md",
    "INTERVIEW_MAP.md",
]
MARKER = "<!-- kvcore-sync -->"


def main() -> int:
    if not SRC.is_dir():
        print(f"源目录不存在: {SRC}", file=sys.stderr)
        return 1
    DST.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        src = SRC / name
        if not src.exists():
            print(f"缺少源文件: {src}", file=sys.stderr)
            return 1
        body = src.read_text(encoding="utf-8").split(MARKER)[0].rstrip()
        footer = (
            f"\n\n{MARKER}\n---\n\n"
            f"> 本文由项目仓库 `Code/kvcore/docs/大厂面试/项目/kvcore/{name}` "
            f"同步生成，请勿在站点目录直接修改；改动后运行 "
            f"`python3 scripts/sync_kvcore_docs.py`。\n"
        )
        (DST / name).write_text(body + footer, encoding="utf-8")
        print(f"synced: {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
