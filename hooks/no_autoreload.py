#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
预览时保留「自动重建」，但去掉「浏览器自动刷新」。

mkdocs serve 的 livereload 实现：每次返回 HTML 时，往 </body> 前注入一段脚本，
脚本轮询 `/livereload/<epoch>/<id>`，服务端 epoch 变大就 location.reload()。

这里直接把注入函数替换成「原样返回」，于是：
  - 文件监听、自动重建、构建完成后才服务的同步逻辑，全部保持不变；
  - 页面里不再有那段脚本，浏览器不会自己刷新；
  - 你想看最新内容时，手动刷新（Cmd+R）即可。

只在 `mkdocs serve` 生效（on_serve 是 dev server 事件），
`mkdocs build` 与 CI 完全不受影响。
"""

from __future__ import annotations


def on_serve(server, config, builder, **kwargs):  # noqa: ARG001
    if not hasattr(server, "_inject_js_into_html"):
        return server

    # 不注入 livereload 脚本：重建照常，页面不自动刷新
    server._inject_js_into_html = lambda content, epoch: content

    # 防抖：停止改动 1.5s 后才构建，避免编辑器的连续保存触发一串全量重建
    server.build_delay = 1.5

    print("[no_autoreload] 已关闭浏览器自动刷新，重建防抖 1.5s：改完文件后手动刷新即可")
    return server
