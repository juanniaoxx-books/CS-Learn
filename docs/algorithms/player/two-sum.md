---
title: 题解动画 · 两数之和
---

# 题解动画 · 两数之和

力扣那条[「画解算法」题解](https://leetcode.cn/problems/two-sum/solutions/6873/jie-suan-fa-1-liang-shu-zhi-he-by-guanpengchn/)顶部的播放器，拆开看其实很朴素：**5 张手绘图 + 一条只有「播放 / 上一张 / 下一张」和 `1 / 5` 计数的控制栏**。

这里把同一件事换成了「数据版」：不存图片，只存每一步的状态，浏览器实时把数组、指针、哈希表和当前代码行画出来。好处是能任意跳步、变速，字号跟着主题走，放大也不糊。

```algo-player
demo: two-sum
```

## 它为什么能「动」

- **构建期**：`hooks/algo_player.py` 把 `algo-player` 围栏里的 YAML 校验一遍，渲染成静态外壳（代码面板是真的 `<pre>`，步骤数据塞进 `<script type="application/json">`）。
- **运行期**：`theme/js/components/algo-player.js` 只做一件事——把第 N 帧的状态刷到 DOM 上，然后按时间轴换下一帧。数组格子、指针、哈希表行都有 CSS 过渡，所以换帧是「滑过去」而不是「跳过去」。
- **状态继承**：`pointers` / `map` / `visited` / `array` 会一直保留，直到某一帧改写；`need` / `result` / `tone` 只作用于当前帧。写步骤时因此不用每帧重复整张表。

没有第三方动画库，也不吃 WebGL：一份 JSON + 不到 500 行原生 JS，零依赖，gzip 后约 8 KB。

## 换个算法：二分查找

同一个组件，换一份 frames 就能讲别的题——`lo` / `hi` / `mid` 三个指针会自动分到不同颜色。

```algo-player
demo: binary-search
```

## 只看图解（不显示代码）

有些题的重点是指针怎么移动、表怎么变，不需要逐行代码。用 `diagram-player` 就行：字段和 `algo-player` 一样，但**不需要 `code`，也不需要 `line`**。

```diagram-player
demo: two-sum-diagram
```

## 在笔记里怎么用

优先**引用现成演示**——演示文件集中在 `docs/_demos/`，一处维护、多处复用：

```yaml
# 写在 algo-player 围栏里，就这一行
demo: two-sum
```

`demo` 后面是 `_demos/` 里的文件名（不含 `.yml`）。块里可以再写 `title` / `autoplay` / `loop` 覆盖演示里的同名字段；改一次 YAML，所有引用它的页面一起更新。

需要在页内当场写一份，再用内联 YAML（字段和演示文件完全一样）：

```yaml
title: 两数之和 · 一次遍历哈希表
lang: cpp
array: [2, 7, 11, 15]
target: 13
mapTitle: seen（值 → 下标）
code: |
  vector<int> twoSum(vector<int>& nums, int target) {
      // ...
  }
frames:
  - line: 2
    caption: 准备一张空哈希表。
  - line: 4
    caption: 还差 11。
    need: 11
    pointers: {i: 0}
```

| 顶层字段 | 作用 |
|---|---|
| `demo` | 引用 `docs/_demos/<名字>.yml`，可与其它字段同时写（覆盖） |
| `title` | 卡片标题 |
| `meta` | 右上角小字，默认是「语言 · N 步」 |
| `lang` | 代码角标：`cpp` / `python` / `java` / `js` / `go` / `rust` … |
| `code` | 代码正文，**行号从 1 开始**，`frame.line` 指向它 |
| `array` | 数组，决定格子的数量和取值 |
| `target` | 右上角 `target = …` 徽标，可省略 |
| `mapTitle` | 哈希表小标题，默认 `map` |
| `autoplay` / `loop` | 进入视口自动播 / 播完循环 |

| 帧字段 | 作用 |
|---|---|
| `line` | 当前高亮的代码行（必填） |
| `caption` | 字幕，一句话说清这一步在干什么 |
| `pointers` | `{名字: 下标}`，名字随你取，自动分色 |
| `map` | `[[键, 值], ...]` 或 `{键: 值}`，整表替换 |
| `mapHit` | 高亮命中的那一行 |
| `visited` | 已经处理过的下标（灰底） |
| `result` | 答案下标（绿底 + 弹出结果条） |
| `need` | 中间徽标，比如「需要 11」 |
| `tone` | `info` / `ok` / `warn`，只改字幕左侧色条 |
| `duration` | 这一帧停留的毫秒数，默认 1500 |

写错了不会静默失败：`mkdocs build --strict` 会直接报出「第 3 帧 line=12 超出 1..9」这类错误，页面路径也在报错里。

!!! note "两点约定"
    - 围栏必须**顶格**写，不能缩进到 `!!!` 提示块或列表里（预处理按列 0 匹配）。
    - `line` 对应的是 `code` 里的第几行，改代码后记得顺手核对一遍。

## 和力扣那个播放器的差别

| | 力扣「画解」 | 这里 |
|---|---|---|
| 素材 | 5 张 PNG | 一份 YAML 步骤 |
| 控制 | 播放 / 上一张 / 下一张 | 播放、单步、重播、拖进度、0.75×–2× |
| 换主题 | 图片固定 | 跟着全站 token 走 |
| 改一处 | 重画重导 | 改一行 YAML |

力扣那套的优势是「手绘感」——真画出来的箭头和抖动，代码画不出来。想要那种味道，把每帧导出成 SVG/PNG 再塞回同一个控制条也不难，这里的 `frames` 已经和渲染层解耦了。
