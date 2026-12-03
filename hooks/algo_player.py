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


def _normalize(raw: Any) -> tuple[dict, list[str]]:
    """校验并补齐默认值，返回 (给前端的 spec, 代码行)。"""
    if not isinstance(raw, dict):
        raise _SpecError(f"{_where()}algo-player 块必须是 YAML 映射（key: value）")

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

        if "line" not in frame:
            raise _SpecError(f"{_where()}第 {i} 帧缺少 line")
        line = _as_int(frame["line"], f"第 {i} 帧的 line")
        if not 1 <= line <= line_count:
            raise _SpecError(
                f"{_where()}第 {i} 帧 line={line} 超出范围 1..{line_count}（code 共 {line_count} 行）"
            )

        out: dict[str, Any] = {
            "line": line,
            "caption": str(frame.get("caption", "") or ""),
        }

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
        "title": str(raw.get("title") or "题解动画"),
        "lang": str(raw.get("lang") or "cpp"),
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


def _render(spec: dict, code_lines: list[str]) -> str:
    """把 spec 渲染成一整行 HTML（不含换行，避免被 Markdown 切成多块）。"""
    title = html.escape(spec["title"])
    lang = html.escape(_LANG_LABEL.get(spec["lang"].lower(), spec["lang"]))
    meta = html.escape(spec["meta"]) or f"{lang} · {len(spec['frames'])} 步"
    frame_total = len(spec["frames"])

    line_html = "".join(
        '<span class="algo-line" data-line="%d">%s</span>'
        % (no, html.escape(text) if text else " ")
        for no, text in enumerate(code_lines, 1)
    )

    payload = json.dumps(spec, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c")

    parts = [
        '<div class="algo-player" data-algo-player data-tone="info" role="region"',
        ' aria-label="%s · 题解动画播放器" tabindex="0">' % title,
        '<script type="application/json" data-algo-spec>%s</script>' % payload,
        '<div class="algo-player__head">',
        '<span class="algo-player__tag">题解动画</span>',
        '<span class="algo-player__title">%s</span>' % title,
        '<span class="algo-player__meta">%s</span>' % meta,
        "</div>",
        '<div class="algo-player__body">',
        '<div class="algo-player__canvas" data-canvas></div>',
        '<div class="algo-player__code">',
        '<div class="algo-player__codebar"><span class="algo-code__lang">%s</span>'
        '<span class="algo-code__hint">空格 播放 / 暂停 · ← → 单步</span></div>' % lang,
        '<pre class="algo-code__pre">%s</pre>' % line_html,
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
        '<noscript><p class="algo-player__noscript">动画需要 JavaScript；完整代码见代码面板。</p></noscript>',
        "</div>",
    ]
    return "".join(parts)


class _AlgoPlayerPreprocessor(Preprocessor):
    def run(self, lines):
        text = "\n".join(lines)
        if "```algo-player" not in text:
            return lines

        def replace(match: re.Match) -> str:
            # 支持整个围栏缩进（例如放进 === 标签页）；先去掉公共缩进再解析 YAML。
            body = textwrap.dedent(match.group("body"))
            try:
                raw = yaml.safe_load(body)
            except yaml.YAMLError as exc:
                raise _SpecError(f"{_where()}algo-player 的 YAML 解析失败：{exc}") from None
            if isinstance(raw, dict):
                raw = _resolve_demo(raw)
            spec, code_lines = _normalize(raw)
            return match.group("indent") + _render(spec, code_lines)

        return _FENCE_RE.sub(replace, text).split("\n")


class _AlgoPlayerExtension(Extension):
    def extendMarkdown(self, md):
        # 优先级 100：抢在 pymdownx.superfences 之前认领 ```algo-player
        md.preprocessors.register(_AlgoPlayerPreprocessor(md), "algo_player", 100)
        md.registerExtension(self)


def on_config(config):
    global _docs_dir
    _docs_dir = config["docs_dir"]
    config["markdown_extensions"].append(_AlgoPlayerExtension())
    return config


def on_page_markdown(markdown, page, config, files):
    global _current_page
    _current_page = page.file.src_uri
    return markdown
