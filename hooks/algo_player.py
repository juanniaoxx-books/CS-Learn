#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
题解动画播放器 · 构建期钩子。

把 Markdown 里的

    ```algo-player
    title: ...
    code: |
      ...
    frames:
      - line: 3
        caption: ...
        pointers: {i: 0}
    ```

渲染成一个静态的播放器外壳（代码面板 + JSON 步骤数据 + 控件），
运行期由 theme/js/components/algo-player.js 读取 JSON 并画动画。

设计取舍
--------
* 用 Preprocessor 而不是 BlockProcessor：YAML 里允许空行，按块解析会被空行切断。
* 输出「一整行」HTML：Python-Markdown 的 HTML 块遇到空行就结束，单行可确保
  整块被当作原始 HTML 原样放行，不会被 md_in_html / smarty 二次加工。
* 代码行、字幕、标题一律 html.escape；JSON 里的 `<` 转成 \\u003c，避免误闭合 script。
"""

from __future__ import annotations

import html
import json
import os
import re
import textwrap
from typing import Any

import yaml
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor
from mkdocs.exceptions import Abort

__all__ = ["on_config", "on_page_markdown"]

# 当前正在渲染的页面（仅用于报错定位；MkDocs 逐页顺序构建）
_current_page = ""

# docs 目录与演示缓存（on_config 时填）
_docs_dir = ""
_demo_cache = {}

_DEMO_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")

_FENCE_RE = re.compile(
    r"(?m)^(?P<indent>[ \t]*)```algo-player[ \t]*\r?\n"
    r"(?P<body>.*?)"
    r"^(?P=indent)```[ \t]*\r?$",
    re.S,
)

_DIAGRAM_FENCE_RE = re.compile(
    r"(?m)^(?P<indent>[ \t]*)```diagram-player[ \t]*\r?\n"
    r"(?P<body>.*?)"
    r"^(?P=indent)```[ \t]*\r?$",
    re.S,
)

_LANG_LABEL = {
    "cpp": "C++",
    "c++": "C++",
    "c": "C",
    "py": "Python",
    "python": "Python",
    "java": "Java",
    "js": "JavaScript",
    "javascript": "JavaScript",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "go": "Go",
    "rs": "Rust",
    "rust": "Rust",
    "kotlin": "Kotlin",
    "swift": "Swift",
}

_TONES = ("info", "ok", "warn")

_ICON_PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M8 5v14l11-7z"/></svg>'
_ICON_PAUSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 5h3.2v14H7zm6.8 0H17v14h-3.2z"/></svg>'
_ICON_PREV = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 5h2.2v14H7zM18 5v14L9.6 12z"/></svg>'
_ICON_NEXT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M14.8 5H17v14h-2.2zM6 5l8.4 7L6 19z"/></svg>'
_ICON_RESTART = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 5V2L7 6l5 4V7a5 5 0 1 1-5 5H5a7 7 0 1 0 7-7z"/></svg>'


class _SpecError(Abort):
    """YAML 规格写错时抛出，直接让 `mkdocs build --strict` 失败。"""


def _where() -> str:
    return f"{_current_page}: " if _current_page else ""


def _available_demos() -> list[str]:
    folder = os.path.join(_docs_dir, "_demos")
    try:
        return sorted(
            os.path.splitext(name)[0]
            for name in os.listdir(folder)
            if name.endswith((".yml", ".yaml"))
        )
    except OSError:
        return []


def _load_demo(name: Any) -> dict:
    if not isinstance(name, str) or not _DEMO_NAME_RE.match(name):
        raise _SpecError(
            f"{_where()}algo-player 的 demo 名不合法：{name!r}（只能用字母、数字、- 和 _）"
        )

    if name in _demo_cache:
        return _demo_cache[name]

    path = os.path.join(_docs_dir, "_demos", f"{name}.yml")
    if not os.path.isfile(path):
        options = "、".join(_available_demos()) or "（docs/_demos 下还没有文件）"
        raise _SpecError(f"{_where()}找不到演示 {name!r}；可用：{options}")

    with open(path, encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    if not isinstance(data, dict):
        raise _SpecError(f"{_where()}演示文件 {name}.yml 必须是一个 YAML 映射")

    _demo_cache[name] = data
    return data


def _resolve_demo(raw: dict) -> dict:
    """把 demo: <名字> 展开成对应 YAML，块内其它字段作为覆盖。"""
    if "demo" not in raw:
        return raw

    spec = dict(_load_demo(raw.get("demo")))
    for key, value in raw.items():
        if key != "demo":
            spec[key] = value
    return spec


def _as_int(value: Any, name: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        raise _SpecError(f"{_where()}algo-player 的 {name} 必须是整数，收到 {value!r}") from None


def _normalize(raw: Any, *, diagram: bool = False) -> tuple[dict, list[str]]:
    """校验并补齐默认值，返回 (给前端的 spec, 代码行)。

    diagram=True 时不要求 code / line，只保留图解需要的字段。
    """
    kind = "diagram-player" if diagram else "algo-player"
    if not isinstance(raw, dict):
        raise _SpecError(f"{_where()}{kind} 块必须是 YAML 映射（key: value）")

    code_lines: list[str] = []
    line_count = 0

    if not diagram:
        code = raw.get("code")
        if not isinstance(code, str) or not code.strip():
            raise _SpecError(f"{_where()}algo-player 缺少 code（字符串，多行用 |）")
        code_lines = code.rstrip("\n").split("\n")
        line_count = len(code_lines)

    frames_raw = raw.get("frames")
    if not isinstance(frames_raw, list) or not frames_raw:
        raise _SpecError(f"{_where()}algo-player 的 frames 必须是非空列表")

    array = raw.get("array")
    if array is None:
        array = []
    if not isinstance(array, list):
        raise _SpecError(f"{_where()}algo-player 的 array 必须是列表，如 [2, 7, 11, 15]")

    frames: list[dict] = []
    for i, frame in enumerate(frames_raw, 1):
        if not isinstance(frame, dict):
            raise _SpecError(f"{_where()}第 {i} 帧必须是映射")

        if diagram:
            line = 0
        else:
            if "line" not in frame:
                raise _SpecError(f"{_where()}第 {i} 帧缺少 line")
            line = _as_int(frame["line"], f"第 {i} 帧的 line")
            if not 1 <= line <= line_count:
                raise _SpecError(
                    f"{_where()}第 {i} 帧 line={line} 超出范围 1..{line_count}（code 共 {line_count} 行）"
                )

        out: dict[str, Any] = {
            "caption": str(frame.get("caption", "") or ""),
        }
        if not diagram:
            out["line"] = line

        if "duration" in frame and frame["duration"] is not None:
            duration = _as_int(frame["duration"], f"第 {i} 帧的 duration")
            out["duration"] = max(300, min(20000, duration))

        tone = frame.get("tone")
        if tone is not None:
            tone = str(tone)
            if tone not in _TONES:
                raise _SpecError(
                    f"{_where()}第 {i} 帧 tone={tone!r} 只能是 {' / '.join(_TONES)}"
                )
            out["tone"] = tone

        if "pointers" in frame and frame["pointers"] is not None:
            pointers = frame["pointers"]
            if not isinstance(pointers, dict):
                raise _SpecError(f"{_where()}第 {i} 帧的 pointers 必须是 {{名字: 下标}}")
            clean = {}
            for name, idx in pointers.items():
                idx = _as_int(idx, f"第 {i} 帧 pointers.{name}")
                if idx < 0 or idx >= len(array):
                    raise _SpecError(
                        f"{_where()}第 {i} 帧 pointers.{name}={idx} 越界（array 长度 {len(array)}）"
                    )
                clean[str(name)] = idx
            out["pointers"] = clean

        if "visited" in frame and frame["visited"] is not None:
            visited = frame["visited"]
            if not isinstance(visited, list):
                raise _SpecError(f"{_where()}第 {i} 帧的 visited 必须是下标列表")
            out["visited"] = [_as_int(v, f"第 {i} 帧的 visited 元素") for v in visited]

        if "result" in frame and frame["result"] is not None:
            result = frame["result"]
            if not isinstance(result, list):
                raise _SpecError(f"{_where()}第 {i} 帧的 result 必须是下标列表")
            out["result"] = [_as_int(v, f"第 {i} 帧的 result 元素") for v in result]

        if "map" in frame and frame["map"] is not None:
            rows = frame["map"]
            if isinstance(rows, dict):
                rows = [[k, v] for k, v in rows.items()]
            if not isinstance(rows, list):
                raise _SpecError(
                    f"{_where()}第 {i} 帧的 map 必须是 [[键, 值], ...] 或 {{键: 值}}"
                )
            clean_rows = []
            for row in rows:
                if isinstance(row, (list, tuple)) and len(row) == 2:
                    clean_rows.append([row[0], row[1]])
                elif isinstance(row, dict) and len(row) == 1:
                    (k, v), = row.items()
                    clean_rows.append([k, v])
                else:
                    raise _SpecError(f"{_where()}第 {i} 帧的 map 行格式不对：{row!r}")
            out["map"] = clean_rows

        if "mapHit" in frame and frame["mapHit"] is not None:
            out["mapHit"] = frame["mapHit"]

        if "array" in frame and frame["array"] is not None:
            if not isinstance(frame["array"], list):
                raise _SpecError(f"{_where()}第 {i} 帧的 array 必须是列表")
            out["array"] = frame["array"]

        # visited / result 是下标，越界多半是写错了
        local_array = out.get("array", array)
        if local_array:
            for field in ("visited", "result"):
                for idx in out.get(field, []):
                    if not 0 <= idx < len(local_array):
                        raise _SpecError(
                            f"{_where()}第 {i} 帧的 {field} 含下标 {idx}，"
                            f"超出 0..{len(local_array) - 1}"
                        )

        if "need" in frame and frame["need"] is not None:
            out["need"] = frame["need"]

        frames.append(out)

    spec = {
        "title": str(raw.get("title") or ("图解动画" if diagram else "题解动画")),
        "lang": "" if diagram else str(raw.get("lang") or "cpp"),
        "meta": str(raw.get("meta") or ""),
        "array": array,
        "frames": frames,
    }

    if raw.get("target") is not None:
        spec["target"] = raw["target"]
    if raw.get("mapTitle"):
        spec["mapTitle"] = str(raw["mapTitle"])
    if raw.get("duration") is not None:
        spec["duration"] = max(300, min(20000, _as_int(raw["duration"], "duration")))
    if raw.get("autoplay"):
        spec["autoplay"] = True
    if raw.get("loop"):
        spec["loop"] = True

    return spec, code_lines


_SCENE_VIEWS = {"tree", "list", "graph"}


def _scene_id(value: Any, what: str) -> str:
    if not isinstance(value, (str, int)):
        raise _SpecError(f"{_where()}{what} 必须是字符串或整数，收到 {value!r}")
    text = str(value).strip()
    if not text:
        raise _SpecError(f"{_where()}{what} 不能为空")
    return text


def _scene_ids(value: Any, what: str, ids: set[str]) -> list[str]:
    if not isinstance(value, list):
        raise _SpecError(f"{_where()}{what} 必须是节点 id 列表")
    out: list[str] = []
    for item in value:
        node_id = _scene_id(item, what + " 的元素")
        if node_id not in ids:
            raise _SpecError(f"{_where()}{what} 引用了不存在的节点 {node_id!r}")
        if node_id not in out:
            out.append(node_id)
    return out


def _scene_layout(view: str, nodes: list[dict], raw_edges: list[dict]) -> tuple[dict, list[dict], float, float]:
    positions: dict[str, tuple[float, float]] = {}

    if view == "tree":
        children: dict[str, list[str]] = {node["id"]: [] for node in nodes}
        roots: list[str] = []
        for node in nodes:
            parent = node["parent"]
            if parent:
                children[parent].append(node["id"])
            else:
                roots.append(node["id"])
        if not roots:
            raise _SpecError(f"{_where()}tree 没有根节点（parent 全都不为空）")

        leaf = 0
        depth_max = 0
        seen: set[str] = set()

        def walk(node_id: str, depth: int) -> float:
            nonlocal leaf, depth_max
            if node_id in seen:
                raise _SpecError(f"{_where()}tree 存在环：节点 {node_id!r} 被重复访问")
            seen.add(node_id)
            kids = children[node_id]
            if kids:
                xs = [walk(kid, depth + 1) for kid in kids]
                x = (min(xs) + max(xs)) / 2
            else:
                x = 60 + leaf * 90
                leaf += 1
            depth_max = max(depth_max, depth)
            positions[node_id] = (x, 60 + depth * 90)
            return x

        for root in roots:
            walk(root, 0)
        if len(seen) != len(nodes):
            raise _SpecError(f"{_where()}tree 有节点无法从根到达（可能存在环或 parent 写错）")

        width = max(180.0, 60 + max(1, leaf) * 90)
        height = max(160.0, 60 + (depth_max + 1) * 90)
        edges = [
            {"from": node["parent"], "to": node["id"], "label": ""}
            for node in nodes if node["parent"]
        ]
        return positions, edges, width, height

    if view == "list":
        order = raw_edges  # 这里只借参数名，调用方传入 order 列表
        if not order:
            raise _SpecError(f"{_where()}list 缺少 order")
        if len(order) != len(nodes) or set(order) != {node["id"] for node in nodes}:
            raise _SpecError(f"{_where()}list 的 order 必须恰好包含所有节点 id，各一次")
        for i, node_id in enumerate(order):
            positions[node_id] = (60 + i * 100, 90)
        edges = [
            {"from": order[i], "to": order[i + 1], "label": ""}
            for i in range(len(order) - 1)
        ]
        return positions, edges, max(180.0, 60 + len(order) * 100), 170.0

    # graph：优先使用显式坐标，否则自动圆形布局
    has_coords = all(
        isinstance(node.get("x"), (int, float)) and isinstance(node.get("y"), (int, float))
        for node in nodes
    )
    if has_coords:
        xs = [float(node["x"]) for node in nodes]
        ys = [float(node["y"]) for node in nodes]
        min_x, min_y = min(xs), min(ys)
        for node in nodes:
            positions[node["id"]] = (float(node["x"]) - min_x + 60, float(node["y"]) - min_y + 60)
        width = max(xs) - min_x + 120
        height = max(ys) - min_y + 120
    else:
        import math
        count = max(1, len(nodes))
        radius = max(90.0, count * 30.0)
        cx = cy = radius + 60
        for i, node in enumerate(nodes):
            angle = -math.pi / 2 + (2 * math.pi * i / count)
            positions[node["id"]] = (cx + radius * math.cos(angle), cy + radius * math.sin(angle))
        width = height = 2 * (radius + 60)

    edges = []
    for edge in raw_edges:
        edges.append({
            "from": edge["from"],
            "to": edge["to"],
            "label": edge.get("label", ""),
        })
    return positions, edges, float(width), float(height)


def _normalize_scene(raw: dict) -> dict:
    view = str(raw.get("view") or "").strip().lower()
    if view not in _SCENE_VIEWS:
        raise _SpecError(f"{_where()}view 只能是 {' / '.join(sorted(_SCENE_VIEWS))}")

    nodes_raw = raw.get("nodes")
    if not isinstance(nodes_raw, list) or not nodes_raw:
        raise _SpecError(f"{_where()}scene 的 nodes 必须是非空列表")

    nodes: list[dict] = []
    ids: set[str] = set()
    for index, item in enumerate(nodes_raw, 1):
        if isinstance(item, str):
            item = {"id": item}
        if not isinstance(item, dict):
            raise _SpecError(f"{_where()}第 {index} 个节点必须是映射或字符串")
        node_id = _scene_id(item.get("id"), f"第 {index} 个节点 id")
        if node_id in ids:
            raise _SpecError(f"{_where()}节点 id 重复：{node_id!r}")
        ids.add(node_id)
        parent = item.get("parent")
        parent = _scene_id(parent, f"第 {index} 个节点的 parent") if parent is not None else None
        nodes.append({
            "id": node_id,
            "label": str(item.get("label", node_id)),
            "parent": parent,
            "x": item.get("x"),
            "y": item.get("y"),
        })

    for node in nodes:
        if node["parent"] and node["parent"] not in ids:
            raise _SpecError(f"{_where()}节点 {node['id']!r} 的 parent {node['parent']!r} 不存在")

    if view == "list":
        order_raw = raw.get("order")
        if not isinstance(order_raw, list) or not order_raw:
            raise _SpecError(f"{_where()}list 缺少 order（节点 id 顺序列表）")
        order = [_scene_id(v, "list.order 的元素") for v in order_raw]
        raw_edges = order
    elif view == "graph":
        edges_raw = raw.get("edges", [])
        if not isinstance(edges_raw, list):
            raise _SpecError(f"{_where()}graph 的 edges 必须是列表")
        raw_edges = []
        for index, edge in enumerate(edges_raw, 1):
            if not isinstance(edge, dict):
                raise _SpecError(f"{_where()}第 {index} 条边必须是映射")
            start = _scene_id(edge.get("from"), f"第 {index} 条边的 from")
            end = _scene_id(edge.get("to"), f"第 {index} 条边的 to")
            if start not in ids or end not in ids:
                raise _SpecError(f"{_where()}第 {index} 条边引用了不存在的节点")
            raw_edges.append({"from": start, "to": end, "label": str(edge.get("label", ""))})
    else:
        raw_edges = []

    frames_raw = raw.get("frames")
    if not isinstance(frames_raw, list) or not frames_raw:
        raise _SpecError(f"{_where()}scene 的 frames 必须是非空列表")

    frames: list[dict] = []
    for index, frame in enumerate(frames_raw, 1):
        if not isinstance(frame, dict):
            raise _SpecError(f"{_where()}第 {index} 帧必须是映射")
        out: dict[str, Any] = {"caption": str(frame.get("caption", "") or "")}
        for key in ("active", "visited", "result"):
            if key in frame and frame[key] is not None:
                out[key] = _scene_ids(frame[key], f"第 {index} 帧的 {key}", ids)
        if "edges" in frame and frame["edges"] is not None:
            raw_frame_edges = frame["edges"]
            if not isinstance(raw_frame_edges, list):
                raise _SpecError(f"{_where()}第 {index} 帧的 edges 必须是 [[from, to], ...]")
            clean_edges = []
            for pair in raw_frame_edges:
                if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                    raise _SpecError(f"{_where()}第 {index} 帧的 edges 元素必须是 [from, to]")
                start = _scene_id(pair[0], f"第 {index} 帧 edges 的 from")
                end = _scene_id(pair[1], f"第 {index} 帧 edges 的 to")
                if start not in ids or end not in ids:
                    raise _SpecError(f"{_where()}第 {index} 帧 edges 引用了不存在的节点")
                clean_edges.append([start, end])
            out["edges"] = clean_edges
        if "duration" in frame and frame["duration"] is not None:
            out["duration"] = max(300, min(20000, _as_int(frame["duration"], f"第 {index} 帧的 duration")))
        tone = frame.get("tone")
        if tone is not None:
            tone = str(tone)
            if tone not in _TONES:
                raise _SpecError(f"{_where()}第 {index} 帧 tone={tone!r} 只能是 {' / '.join(_TONES)}")
            out["tone"] = tone
        frames.append(out)

    positions, edges, width, height = _scene_layout(view, nodes, raw_edges)
    for node in nodes:
        node["x"], node["y"] = positions[node["id"]]

    return {
        "title": str(raw.get("title") or "图解动画"),
        "meta": str(raw.get("meta") or ""),
        "view": view,
        "nodes": nodes,
        "edges": edges,
        "frames": frames,
        "width": width,
        "height": height,
    }


def _render_scene(spec: dict) -> str:
    import html as html_mod

    title = html_mod.escape(spec["title"])
    frame_total = len(spec["frames"])
    meta = html_mod.escape(spec["meta"]) or f"图解 · {frame_total} 步"
    width = spec["width"]
    height = spec["height"]

    def esc(value: Any) -> str:
        return html_mod.escape(str(value))

    positions = {node["id"]: (node["x"], node["y"]) for node in spec["nodes"]}
    svg: list[str] = [
        '<svg class="scene-svg" viewBox="0 0 %s %s" role="img" aria-label="%s">'
        % (width, height, title),
        '<style>',
        '.scene-node__box{fill:#fff;stroke:#d8dce4;stroke-width:1.6}',
        '.scene-node__label{fill:#16181d;font-family:ui-monospace,Menlo,monospace;font-size:12px;font-weight:600}',
        '.scene-edge{fill:none;stroke:#d8dce4;stroke-width:1.6}',
        '.scene-edge__label{fill:#8a919e;font-family:ui-monospace,Menlo,monospace;font-size:10px}',
        '.scene-node.is-active .scene-node__box{fill:#eff4ff;stroke:#2f6df6;stroke-width:2.2}',
        '.scene-node.is-active .scene-node__label{fill:#2f6df6}',
        '.scene-node.is-visited .scene-node__box{fill:#e9f8f2;stroke:#0f9d76}',
        '.scene-node.is-result .scene-node__box{fill:#fdf3e5;stroke:#b45309}',
        '.scene-node.is-result .scene-node__label{fill:#b45309}',
        '.scene-edge.is-active{stroke:#2f6df6;stroke-width:2.4}',
        '</style>',
        '<defs><marker id="scene-arrow" viewBox="0 0 10 10" refX="9" refY="5"',
        ' markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M 0 0 L 10 5 L 0 10 z" fill="currentColor"/></marker></defs>',
    ]

    for edge in spec["edges"]:
        start = edge["from"]
        end = edge["to"]
        if start not in positions or end not in positions:
            continue
        x1, y1 = positions[start]
        x2, y2 = positions[end]
        dx, dy = x2 - x1, y2 - y1
        length = max(1.0, (dx * dx + dy * dy) ** 0.5)
        pad = 32.0
        ax1, ay1 = x1 + dx / length * pad, y1 + dy / length * pad
        ax2, ay2 = x2 - dx / length * pad, y2 - dy / length * pad
        edge_key = "|".join(sorted([str(start), str(end)]))
        svg.append(
            '<line class="scene-edge" data-edge="%s" data-from="%s" data-to="%s"'
            ' x1="%s" y1="%s" x2="%s" y2="%s" marker-end="url(#scene-arrow)"/>'
            % (esc(edge_key), esc(start), esc(end), ax1, ay1, ax2, ay2)
        )
        if edge.get("label"):
            svg.append(
                '<text class="scene-edge__label" x="%s" y="%s" text-anchor="middle">%s</text>'
                % ((x1 + x2) / 2, (y1 + y2) / 2 - 8, esc(edge["label"]))
            )

    for node in spec["nodes"]:
        x, y = positions[node["id"]]
        svg.append(
            '<g class="scene-node" data-node="%s" transform="translate(%s, %s)">'
            % (esc(node["id"]), x, y)
        )
        svg.append('<rect class="scene-node__box" x="-28" y="-19" width="56" height="38" rx="9"/>')
        svg.append('<text class="scene-node__label" text-anchor="middle" dominant-baseline="central">%s</text>' % esc(node["label"]))
        svg.append("</g>")

    svg.append("</svg>")

    payload = json.dumps(spec, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c")

    parts = [
        '<div class="algo-player algo-player--diagram algo-player--scene" data-scene-player',
        ' data-tone="info" role="region" aria-label="%s · 图解播放器" tabindex="0">' % title,
        '<script type="application/json" data-scene-spec>%s</script>' % payload,
        '<div class="algo-player__head">',
        '<span class="algo-player__tag">图解动画</span>',
        '<span class="algo-player__title">%s</span>' % title,
        '<span class="algo-player__meta">%s</span>' % meta,
        "</div>",
        '<div class="algo-player__body" style="grid-template-columns:minmax(0,1fr)">',
        '<div class="algo-player__canvas algo-player__canvas--scene" data-scene-canvas>',
        "".join(svg),
        "</div>",
        "</div>",
        '<div class="algo-player__caption">',
        '<p class="algo-player__note" data-note aria-live="polite">准备播放</p>',
        "</div>",
        '<div class="algo-player__controls">',
        '<button type="button" class="algo-btn algo-btn--play" data-act="toggle" aria-label="播放">%s</button>'
        % _ICON_PLAY,
        '<button type="button" class="algo-btn" data-act="prev" aria-label="上一步" title="上一步（←）">%s</button>'
        % _ICON_PREV,
        '<button type="button" class="algo-btn" data-act="next" aria-label="下一步" title="下一步（→）">%s</button>'
        % _ICON_NEXT,
        '<button type="button" class="algo-btn" data-act="restart" aria-label="重播" title="重播">%s</button>'
        % _ICON_RESTART,
        '<div class="algo-progress" data-act="seek" role="slider" aria-label="播放进度"'
        ' aria-valuemin="1" aria-valuemax="%d" aria-valuenow="1" tabindex="-1">'
        '<div class="algo-progress__fill" data-fill></div></div>' % frame_total,
        '<span class="algo-counter" data-counter>1 / %d</span>' % frame_total,
        '<button type="button" class="algo-btn algo-btn--speed" data-act="speed"'
        ' aria-label="播放速度" title="播放速度">1×</button>',
        "</div>",
        '<noscript><p class="algo-player__noscript">图解需要 JavaScript。</p></noscript>',
        "</div>",
    ]
    return "".join(parts)


_BOARD_TYPES = {"group", "box", "table", "stack", "arrow", "label"}


def _board_num(value: Any, what: str, default: float | None = None) -> float:
    if value is None and default is not None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        raise _SpecError(f"{_where()}board 的 {what} 必须是数字，收到 {value!r}") from None


def _normalize_board(raw: dict) -> dict:
    canvas = raw.get("canvas") or {}
    if not isinstance(canvas, dict):
        raise _SpecError(f"{_where()}board 的 canvas 必须是映射")
    width = _board_num(canvas.get("width"), "canvas.width", 1000)
    height = _board_num(canvas.get("height"), "canvas.height", 600)

    elements_raw = raw.get("elements")
    if not isinstance(elements_raw, list) or not elements_raw:
        raise _SpecError(f"{_where()}board 的 elements 必须是非空列表")

    elements: list[dict] = []
    ids: set[str] = set()
    for i, item in enumerate(elements_raw, 1):
        if not isinstance(item, dict):
            raise _SpecError(f"{_where()}board 第 {i} 个元素必须是映射")
        kind = str(item.get("type") or "").strip().lower()
        if kind not in _BOARD_TYPES:
            raise _SpecError(f"{_where()}board 第 {i} 个元素 type 不支持：{kind!r}")
        elem_id = _scene_id(item.get("id"), f"board 第 {i} 个元素 id")
        if elem_id in ids:
            raise _SpecError(f"{_where()}board 元素 id 重复：{elem_id!r}")
        ids.add(elem_id)
        elem = {
            "id": elem_id,
            "type": kind,
            "x": _board_num(item.get("x"), f"{elem_id}.x", 0),
            "y": _board_num(item.get("y"), f"{elem_id}.y", 0),
            "width": _board_num(item.get("width"), f"{elem_id}.width", 0),
            "height": _board_num(item.get("height"), f"{elem_id}.height", 0),
            "label": str(item.get("label") or ""),
            "dashed": bool(item.get("dashed")),
        }
        if kind == "table":
            columns = item.get("columns")
            rows = item.get("rows")
            if not isinstance(columns, list) or not columns:
                raise _SpecError(f"{_where()}table {elem_id!r} 缺少 columns")
            if not isinstance(rows, list) or not rows:
                raise _SpecError(f"{_where()}table {elem_id!r} 缺少 rows")
            elem["columns"] = [str(c) for c in columns]
            elem["rows"] = [[str(c) for c in row] for row in rows]
            elem["row_height"] = _board_num(item.get("row_height"), f"{elem_id}.row_height", 32)
            elem["header_height"] = _board_num(item.get("header_height"), f"{elem_id}.header_height", 32)
            if not elem["width"]:
                elem["width"] = max(80.0, len(columns) * 110.0)
            elem["height"] = elem["header_height"] + len(rows) * elem["row_height"]
        elif kind == "stack":
            rows = item.get("rows")
            if not isinstance(rows, list) or not rows:
                raise _SpecError(f"{_where()}stack {elem_id!r} 缺少 rows")
            elem["rows"] = [str(c) for c in rows]
            elem["row_height"] = _board_num(item.get("row_height"), f"{elem_id}.row_height", 32)
            if not elem["width"]:
                elem["width"] = 120.0
            elem["height"] = len(rows) * elem["row_height"]
        elif kind == "box":
            elem["width"] = elem["width"] or 140.0
            elem["height"] = elem["height"] or 64.0
        elif kind == "group":
            elem["width"] = elem["width"] or 300.0
            elem["height"] = elem["height"] or 160.0
        elif kind == "arrow":
            start = item.get("from")
            end = item.get("to")
            if not isinstance(start, dict) or not isinstance(end, dict):
                raise _SpecError(f"{_where()}arrow {elem_id!r} 需要 from / to 映射")
            elem["from"] = start
            elem["to"] = end
            elem["via"] = item.get("via") or []
            elem["label"] = str(item.get("label") or "")
        elif kind == "label":
            elem["size"] = _board_num(item.get("size"), f"{elem_id}.size", 14)
        elements.append(elem)

    by_id = {e["id"]: e for e in elements}

    def row_anchor(ref: dict, default_side: str) -> tuple[float, float]:
        ref_id = _scene_id(ref.get("id"), "箭头端点 id")
        if ref_id not in by_id:
            raise _SpecError(f"{_where()}箭头引用了不存在的元素 {ref_id!r}")
        elem = by_id[ref_id]
        if elem["type"] not in ("table", "stack", "box", "group"):
            raise _SpecError(f"{_where()}箭头不能锚定到 {elem['type']} 元素 {ref_id!r}")
        row = ref.get("row")
        side = str(ref.get("side") or default_side)
        x, y, w, h = elem["x"], elem["y"], elem["width"], elem["height"]
        if row is not None and elem["type"] in ("table", "stack"):
            row = int(row)
            rows = elem.get("rows", [])
            if not 0 <= row < len(rows):
                raise _SpecError(f"{_where()}箭头端点 {ref_id!r} 的 row={row} 越界")
            row_h = elem["row_height"]
            if elem["type"] == "table":
                row_y = y + elem["header_height"] + row * row_h + row_h / 2
            else:
                row_y = y + row * row_h + row_h / 2
            if side == "left":
                return x, row_y
            return x + w, row_y
        cy = y + h / 2
        if side == "left":
            return x, cy
        if side == "right":
            return x + w, cy
        if side == "top":
            return x + w / 2, y
        return x + w / 2, y + h

    # 收集可以 focus 的 item id：元素本身 + 表格/栈的行
    item_ids = set(ids)
    for elem in elements:
        if elem["type"] in ("table", "stack"):
            for i in range(len(elem["rows"])):
                item_ids.add(f"{elem['id']}:{i}")

    frames_raw = raw.get("frames")
    if not isinstance(frames_raw, list) or not frames_raw:
        raise _SpecError(f"{_where()}board 的 frames 必须是非空列表")
    frames: list[dict] = []
    for i, frame in enumerate(frames_raw, 1):
        if not isinstance(frame, dict):
            raise _SpecError(f"{_where()}board 第 {i} 帧必须是映射")
        out = {"caption": str(frame.get("caption", "") or "")}
        if "focus" in frame:
            focus_raw = frame["focus"]
            if not isinstance(focus_raw, list):
                raise _SpecError(f"{_where()}board 第 {i} 帧的 focus 必须是列表")
            focus = []
            for item in focus_raw:
                item_id = _scene_id(item, f"board 第 {i} 帧 focus 元素")
                if item_id not in item_ids:
                    raise _SpecError(f"{_where()}board 第 {i} 帧 focus 引用了不存在的元素 {item_id!r}")
                focus.append(item_id)
            out["focus"] = focus
        if "error" in frame:
            error_raw = frame["error"]
            if not isinstance(error_raw, list):
                raise _SpecError(f"{_where()}board 第 {i} 帧的 error 必须是列表")
            bad = []
            for item in error_raw:
                item_id = _scene_id(item, f"board 第 {i} 帧 error 元素")
                if item_id not in item_ids:
                    raise _SpecError(f"{_where()}board 第 {i} 帧 error 引用了不存在的元素 {item_id!r}")
                bad.append(item_id)
            out["error"] = bad
        if "set" in frame and frame["set"] is not None:
            sets = frame["set"]
            if not isinstance(sets, dict):
                raise _SpecError(f"{_where()}board 第 {i} 帧的 set 必须是 {{元素 id: 文本}}")
            clean_sets = {}
            for key, value in sets.items():
                item_id = _scene_id(key, f"board 第 {i} 帧 set 的元素")
                if item_id not in by_id:
                    raise _SpecError(f"{_where()}board 第 {i} 帧 set 引用了不存在的元素 {item_id!r}")
                if by_id[item_id]["type"] not in ("box", "label"):
                    raise _SpecError(
                        f"{_where()}board 第 {i} 帧 set 只支持 box / label，{item_id!r} 是 {by_id[item_id]['type']}"
                    )
                clean_sets[item_id] = str(value)
            out["set"] = clean_sets
        if "camera" in frame:
            cam = frame["camera"]
            if not isinstance(cam, dict):
                raise _SpecError(f"{_where()}board 第 {i} 帧的 camera 必须是映射")
            cw = _board_num(cam.get("width"), f"board 第 {i} 帧 camera.width", 0)
            ch = _board_num(cam.get("height"), f"board 第 {i} 帧 camera.height", 0)
            if cw <= 0 or ch <= 0:
                raise _SpecError(f"{_where()}board 第 {i} 帧 camera 的 width/height 必须大于 0")
            out["camera"] = {
                "x": _board_num(cam.get("x"), f"board 第 {i} 帧 camera.x", 0),
                "y": _board_num(cam.get("y"), f"board 第 {i} 帧 camera.y", 0),
                "width": cw,
                "height": ch,
            }
        if "duration" in frame and frame["duration"] is not None:
            out["duration"] = max(300, min(20000, _as_int(frame["duration"], f"board 第 {i} 帧 duration")))
        tone = frame.get("tone")
        if tone is not None:
            tone = str(tone)
            if tone not in _TONES:
                raise _SpecError(f"{_where()}board 第 {i} 帧 tone={tone!r} 只能是 {' / '.join(_TONES)}")
            out["tone"] = tone
        frames.append(out)

    for elem in elements:
        if elem["type"] == "arrow":
            start = row_anchor(elem["from"], "right")
            end = row_anchor(elem["to"], "left")
            elem["start"] = start
            elem["end"] = end

    return {
        "title": str(raw.get("title") or "图解动画"),
        "meta": str(raw.get("meta") or ""),
        "view": "board",
        "width": width,
        "height": height,
        "zoom": bool(raw.get("zoom", True)),
        "elements": elements,
        "frames": frames,
    }


def _normalize_board_code(raw: dict) -> tuple[dict, list[str]]:
    """board + 可选代码面板：给每帧补 line，并校验行号。"""
    code = raw.get("code")
    if not isinstance(code, str) or not code.strip():
        raise _SpecError(f"{_where()}board 代码模式缺少 code")
    code_lines = code.rstrip("\n").split("\n")
    spec = _normalize_board(raw)
    frames_raw = raw.get("frames")
    for i, frame in enumerate(frames_raw, 1):
        if "line" not in frame:
            raise _SpecError(f"{_where()}board 第 {i} 帧缺少 line")
        line = _as_int(frame["line"], f"board 第 {i} 帧的 line")
        if not 1 <= line <= len(code_lines):
            raise _SpecError(
                f"{_where()}board 第 {i} 帧 line={line} 超出范围 1..{len(code_lines)}"
            )
        spec["frames"][i - 1]["line"] = line
    spec["lang"] = str(raw.get("lang") or "cpp")
    return spec, code_lines


def _render_board(spec: dict, code_lines: list[str] | None = None) -> str:
    title = html.escape(spec["title"])
    frame_total = len(spec["frames"])
    meta = html.escape(spec["meta"]) or f"图解 · {frame_total} 步"
    width, height = spec["width"], spec["height"]
    elements = spec["elements"]
    has_code = bool(code_lines)
    lang = html.escape(_LANG_LABEL.get(str(spec.get("lang", "cpp")).lower(), str(spec.get("lang", "cpp")))) if has_code else ""
    line_html = "".join(
        '<span class="algo-line" data-code-line data-line="%d">%s</span>'
        % (no, html.escape(text) if text else " ")
        for no, text in enumerate(code_lines or [], 1)
    )

    svg: list[str] = [
        '<svg class="board-svg" viewBox="0 0 %s %s" role="img" aria-label="%s">'
        % (width, height, title),
        '<style>',
        '.board-label{fill:#8a919e;font-family:ui-monospace,Menlo,monospace;font-size:13px}',
        '.board-group__box{fill:transparent;stroke:#d8dce4;stroke-width:1.4}',
        '.board-group__box.is-dashed{stroke-dasharray:5 4}',
        '.board-group__label{fill:#8a919e;font-family:system-ui,sans-serif;font-size:12px}',
        '.board-box__rect{fill:#fff;stroke:#d8dce4;stroke-width:1.5}',
        '.board-box__label{fill:#16181d;font-family:system-ui,sans-serif;font-size:13px;font-weight:600}',
        '.board-table__frame,.board-stack__frame{fill:#fff;stroke:#d8dce4;stroke-width:1.4}',
        '.board-table__head{fill:#8a919e;font-family:ui-monospace,Menlo,monospace;font-size:11px;font-weight:600}',
        '.board-row__bg{fill:transparent;stroke:#e8eaef;stroke-width:1}',
        '.board-cell{fill:#4b5563;font-family:ui-monospace,Menlo,monospace;font-size:11px}',
        '.board-arrow{fill:none;stroke:#d8dce4;stroke-width:1.5}',
        '.board-arrow__label{fill:#8a919e;font-family:ui-monospace,Menlo,monospace;font-size:10px}',
        '.board-row.is-active .board-row__bg{fill:#eff4ff;stroke:#c9dafd}',
        '.board-row.is-active .board-cell{fill:#2f6df6;font-weight:600}',
        '.board-arrow.is-active{stroke:#2f6df6;stroke-width:2.5}',
        '.board-row.is-error .board-row__bg{fill:#fdeceb;stroke:#cf3128}',
        '.board-row.is-error .board-cell{fill:#cf3128;font-weight:600}',
        '.board-arrow.is-error{stroke:#cf3128;stroke-width:2.5}',
        '.board-box.is-error .board-box__rect,.board-group.is-error .board-group__box{fill:#fdeceb;stroke:#cf3128}',
        '.board-error-badge{fill:#cf3128;stroke:#fff;stroke-width:3px;paint-order:stroke;font-family:system-ui,sans-serif;font-size:16px;font-weight:700}',
        '</style>',
        '<defs><marker id="board-arrow" viewBox="0 0 10 10" refX="9" refY="5"',
        ' markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M 0 0 L 10 5 L 0 10 z" fill="currentColor"/></marker></defs>',
    ]

    def esc(value: Any) -> str:
        return html.escape(str(value))

    for elem in elements:
        kind = elem["type"]
        if kind == "label":
            svg.append(
                '<text class="board-label" data-board-item="%s" x="%s" y="%s" font-size="%s">%s</text>'
                % (esc(elem["id"]), elem["x"], elem["y"], elem.get("size", 14), esc(elem["label"]))
            )
            continue
        if kind == "arrow":
            path = "M %s %s" % elem["start"]
            for point in elem.get("via") or []:
                path += " L %s %s" % (point[0], point[1])
            path += " L %s %s" % elem["end"]
            svg.append(
                '<path class="board-arrow" data-board-item="%s" d="%s" marker-end="url(#board-arrow)"/>'
                % (esc(elem["id"]), path)
            )
            if elem["label"]:
                mx = (elem["start"][0] + elem["end"][0]) / 2
                my = (elem["start"][1] + elem["end"][1]) / 2
                svg.append('<text class="board-arrow__label" x="%s" y="%s" text-anchor="middle">%s</text>' % (mx, my - 6, esc(elem["label"])))
            continue

        svg.append(
            '<g class="board-%s" data-board-item="%s">' % (kind, esc(elem["id"]))
        )
        if kind == "group":
            svg.append(
                '<rect class="board-group__box%s" x="%s" y="%s" width="%s" height="%s" rx="8"/>'
                % (" is-dashed" if elem["dashed"] else "", elem["x"], elem["y"], elem["width"], elem["height"])
            )
            if elem["label"]:
                svg.append('<text class="board-group__label" x="%s" y="%s">%s</text>' % (elem["x"] + 10, elem["y"] - 8, esc(elem["label"])))
        elif kind == "box":
            svg.append('<rect class="board-box__rect" x="%s" y="%s" width="%s" height="%s" rx="6"/>' % (elem["x"], elem["y"], elem["width"], elem["height"]))
            # 文字节点总是生成：帧里的 set 可能给「初始为空」的格子填内容
            svg.append('<text class="board-box__label" x="%s" y="%s" text-anchor="middle">%s</text>' % (elem["x"] + elem["width"] / 2, elem["y"] + elem["height"] / 2, esc(elem["label"])))
        elif kind == "table":
            col_w = elem["width"] / len(elem["columns"])
            svg.append('<rect class="board-table__frame" x="%s" y="%s" width="%s" height="%s" rx="3"/>' % (elem["x"], elem["y"], elem["width"], elem["height"]))
            for c, col in enumerate(elem["columns"]):
                svg.append('<text class="board-table__head" x="%s" y="%s" text-anchor="middle">%s</text>' % (elem["x"] + col_w * (c + 0.5), elem["y"] + elem["header_height"] / 2 + 4, esc(col)))
            for r, row in enumerate(elem["rows"]):
                row_y = elem["y"] + elem["header_height"] + r * elem["row_height"]
                svg.append('<g class="board-row" data-board-item="%s">' % esc(elem["id"] + ":" + str(r)))
                svg.append('<rect class="board-row__bg" x="%s" y="%s" width="%s" height="%s"/>' % (elem["x"], row_y, elem["width"], elem["row_height"]))
                for c, value in enumerate(row[:len(elem["columns"])]):
                    svg.append('<text class="board-cell" x="%s" y="%s" text-anchor="middle">%s</text>' % (elem["x"] + col_w * (c + 0.5), row_y + elem["row_height"] / 2 + 4, esc(value)))
                svg.append("</g>")
        elif kind == "stack":
            svg.append('<rect class="board-stack__frame" x="%s" y="%s" width="%s" height="%s" rx="3"/>' % (elem["x"], elem["y"], elem["width"], elem["height"]))
            for r, value in enumerate(elem["rows"]):
                row_y = elem["y"] + r * elem["row_height"]
                svg.append('<g class="board-row" data-board-item="%s">' % esc(elem["id"] + ":" + str(r)))
                svg.append('<rect class="board-row__bg" x="%s" y="%s" width="%s" height="%s"/>' % (elem["x"], row_y, elem["width"], elem["row_height"]))
                svg.append('<text class="board-cell" x="%s" y="%s" text-anchor="middle">%s</text>' % (elem["x"] + elem["width"] / 2, row_y + elem["row_height"] / 2 + 4, esc(value)))
                svg.append("</g>")
        svg.append("</g>")

    svg.append("</svg>")
    payload = json.dumps(spec, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c")

    body_class = "algo-player__body"
    parts = [
        '<div class="algo-player %s" data-scene-player' % ("algo-player--board-code" if has_code else "algo-player--diagram algo-player--board"),
        ' data-board-player data-tone="info" role="region" aria-label="%s · 图解播放器" tabindex="0">' % title,
        '<script type="application/json" data-scene-spec>%s</script>' % payload,
        '<div class="algo-player__head">',
        '<span class="algo-player__tag">%s</span>' % ("题解动画" if has_code else "图解动画"),
        '<span class="algo-player__title">%s</span>' % title,
        '<span class="algo-player__meta">%s</span>' % meta,
        "</div>",
        '<div class="%s">' % body_class,
        '<div class="algo-player__canvas algo-player__canvas--scene algo-player__canvas--board" data-scene-canvas>',
        *((
            '<div class="board-camera" data-board-camera>',
            '<button type="button" class="board-camera__btn" data-act="zoom-out" aria-label="缩小">−</button>',
            '<span class="board-camera__value" data-zoom>100%</span>',
            '<button type="button" class="board-camera__btn" data-act="zoom-in" aria-label="放大">+</button>',
            '<button type="button" class="board-camera__btn board-camera__btn--reset" data-act="zoom-reset">重置</button>',
            "</div>",
        ) if spec.get("zoom", True) else ()),
        "".join(svg),
        "</div>",
        *(['<div class="algo-player__code">',
             '<div class="algo-player__codebar"><span class="algo-code__lang">%s</span>'
             '<span class="algo-code__hint">空格 播放 / 暂停 · ← → 单步</span></div>' % lang,
             '<pre class="algo-code__pre">%s</pre>' % line_html,
             '</div>'] if has_code else []),
        "</div>",
        '<div class="algo-player__caption">',
        '<p class="algo-player__note" data-note aria-live="polite">准备播放</p>',
        "</div>",
        '<div class="algo-player__controls">',
        '<button type="button" class="algo-btn algo-btn--play" data-act="toggle" aria-label="播放">%s</button>'
        % _ICON_PLAY,
        '<button type="button" class="algo-btn" data-act="prev" aria-label="上一步" title="上一步（←）">%s</button>'
        % _ICON_PREV,
        '<button type="button" class="algo-btn" data-act="next" aria-label="下一步" title="下一步（→）">%s</button>'
        % _ICON_NEXT,
        '<button type="button" class="algo-btn" data-act="restart" aria-label="重播" title="重播">%s</button>'
        % _ICON_RESTART,
        '<div class="algo-progress" data-act="seek" role="slider" aria-label="播放进度"'
        ' aria-valuemin="1" aria-valuemax="%d" aria-valuenow="1" tabindex="-1">'
        '<div class="algo-progress__fill" data-fill></div></div>' % frame_total,
        '<span class="algo-counter" data-counter>1 / %d</span>' % frame_total,
        '<button type="button" class="algo-btn algo-btn--speed" data-act="speed"'
        ' aria-label="播放速度" title="播放速度">1×</button>',
        "</div>",
        '<noscript><p class="algo-player__noscript">图解需要 JavaScript。</p></noscript>',
        "</div>",
    ]
    return "".join(parts)


def _render(spec: dict, code_lines: list[str], *, diagram: bool = False) -> str:
    """把 spec 渲染成一整行 HTML（不含换行，避免被 Markdown 切成多块）。"""
    title = html.escape(spec["title"])
    lang = html.escape(_LANG_LABEL.get(spec["lang"].lower(), spec["lang"])) if not diagram else ""
    frame_total = len(spec["frames"])
    meta = html.escape(spec["meta"]) or (
        f"图解 · {frame_total} 步" if diagram else f"{lang} · {frame_total} 步"
    )

    line_html = "".join(
        '<span class="algo-line" data-line="%d">%s</span>'
        % (no, html.escape(text) if text else " ")
        for no, text in enumerate(code_lines, 1)
    )

    payload = json.dumps(spec, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\u003c")

    body = [
        '<div class="algo-player__body"%s>' % (' style="grid-template-columns:minmax(0,1fr)"' if diagram else ''),
        '<div class="algo-player__canvas" data-canvas></div>',
    ]
    if not diagram:
        body.extend([
            '<div class="algo-player__code">',
            '<div class="algo-player__codebar"><span class="algo-code__lang">%s</span>'
            '<span class="algo-code__hint">空格 播放 / 暂停 · ← → 单步</span></div>' % lang,
            '<pre class="algo-code__pre">%s</pre>' % line_html,
            "</div>",
        ])
    body.append("</div>")

    parts = [
        '<div class="algo-player%s" data-algo-player data-tone="info" role="region"'
        % (" algo-player--diagram" if diagram else ""),
        ' aria-label="%s · %s播放器" tabindex="0">'
        % (title, "图解" if diagram else "题解动画"),
        '<script type="application/json" data-algo-spec>%s</script>' % payload,
        '<div class="algo-player__head">',
        '<span class="algo-player__tag">%s</span>' % ("图解动画" if diagram else "题解动画"),
        '<span class="algo-player__title">%s</span>' % title,
        '<span class="algo-player__meta">%s</span>' % meta,
        "</div>",
        *body,
        '<div class="algo-player__caption">',
        '<p class="algo-player__note" data-note aria-live="polite">准备播放</p>',
        "</div>",
        '<div class="algo-player__controls">',
        '<button type="button" class="algo-btn algo-btn--play" data-act="toggle" aria-label="播放">%s</button>'
        % _ICON_PLAY,
        '<button type="button" class="algo-btn" data-act="prev" aria-label="上一步" title="上一步（←）">%s</button>'
        % _ICON_PREV,
        '<button type="button" class="algo-btn" data-act="next" aria-label="下一步" title="下一步（→）">%s</button>'
        % _ICON_NEXT,
        '<button type="button" class="algo-btn" data-act="restart" aria-label="重播" title="重播">%s</button>'
        % _ICON_RESTART,
        '<div class="algo-progress" data-act="seek" role="slider" aria-label="播放进度"'
        ' aria-valuemin="1" aria-valuemax="%d" aria-valuenow="1" tabindex="-1">'
        '<div class="algo-progress__fill" data-fill></div></div>' % frame_total,
        '<span class="algo-counter" data-counter>1 / %d</span>' % frame_total,
        '<button type="button" class="algo-btn algo-btn--speed" data-act="speed"'
        ' aria-label="播放速度" title="播放速度">1×</button>',
        "</div>",
        '<noscript><p class="algo-player__noscript">%s</p></noscript>'
        % ("图解需要 JavaScript。" if diagram else "动画需要 JavaScript；完整代码见代码面板。"),
        "</div>",
    ]
    return "".join(parts)


class _AlgoPlayerPreprocessor(Preprocessor):
    def run(self, lines):
        text = "\n".join(lines)
        fence = chr(96) * 3
        if fence + "algo-player" not in text and fence + "diagram-player" not in text:
            return lines

        def replace(match: re.Match, diagram: bool) -> str:
            # 支持整个围栏缩进（例如放进 === 标签页）；先去掉公共缩进再解析 YAML。
            body = textwrap.dedent(match.group("body"))
            try:
                raw = yaml.safe_load(body)
            except yaml.YAMLError as exc:
                raise _SpecError(f"{_where()}播放器的 YAML 解析失败：{exc}") from None
            if isinstance(raw, dict):
                raw = _resolve_demo(raw)
            if isinstance(raw, dict):
                view = str(raw.get("view") or "").strip().lower()
                if diagram and view == "board":
                    return match.group("indent") + _render_board(_normalize_board(raw))
                if not diagram and view == "board":
                    spec, code_lines = _normalize_board_code(raw)
                    return match.group("indent") + _render_board(spec, code_lines)
                if diagram and view in _SCENE_VIEWS:
                    return match.group("indent") + _render_scene(_normalize_scene(raw))
            spec, code_lines = _normalize(raw, diagram=diagram)
            return match.group("indent") + _render(spec, code_lines, diagram=diagram)

        text = _DIAGRAM_FENCE_RE.sub(lambda m: replace(m, True), text)
        return _FENCE_RE.sub(lambda m: replace(m, False), text).split("\n")


class _AlgoPlayerExtension(Extension):
    def extendMarkdown(self, md):
        # 优先级 100：抢在 pymdownx.superfences 之前认领 ```algo-player
        md.preprocessors.register(_AlgoPlayerPreprocessor(md), "algo_player", 100)
        md.registerExtension(self)


def on_config(config):
    global _docs_dir
    _docs_dir = config["docs_dir"]
    # mkdocs serve 是常驻进程：每次重建都清掉 demo 缓存，改了 _demos/*.yml 才能立刻生效
    _demo_cache.clear()
    config["markdown_extensions"].append(_AlgoPlayerExtension())
    return config


def on_page_markdown(markdown, page, config, files):
    global _current_page
    _current_page = page.file.src_uri
    return markdown
