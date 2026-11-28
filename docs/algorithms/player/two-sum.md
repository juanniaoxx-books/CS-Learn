---
title: 题解动画 · 两数之和
---

# 题解动画 · 两数之和

力扣那条[「画解算法」题解](https://leetcode.cn/problems/two-sum/solutions/6873/jie-suan-fa-1-liang-shu-zhi-he-by-guanpengchn/)顶部的播放器，拆开看其实很朴素：**5 张手绘图 + 一条只有「播放 / 上一张 / 下一张」和 `1 / 5` 计数的控制栏**。

这里把同一件事换成了「数据版」：不存图片，只存每一步的状态，浏览器实时把数组、指针、哈希表和当前代码行画出来。好处是能任意跳步、变速，字号跟着主题走，放大也不糊。

```algo-player
title: 两数之和 · 一次遍历哈希表
meta: LC 1 · C++ · O(n)
lang: cpp
array: [2, 7, 11, 15]
target: 13
mapTitle: seen（值 → 下标）
code: |
  vector<int> twoSum(vector<int>& nums, int target) {
      unordered_map<int, int> seen;
      for (int i = 0; i < (int)nums.size(); ++i) {
          int need = target - nums[i];
          auto it = seen.find(need);
          if (it != seen.end()) {
              return {it->second, i};
          }
          seen[nums[i]] = i;
      }
      return {};
  }
frames:
  - line: 2
    duration: 2000
    caption: 准备一张空哈希表，用来记录「值 → 下标」。查表 O(1)，这才是它能快过暴力枚举的原因。
  - line: 3
    caption: i = 0，取出 nums[0] = 2。
    pointers: {i: 0}
  - line: 4
    caption: 还差 13 − 2 = 11。need 才是能和当前数配对的数。
    need: 11
  - line: 5
    caption: 在 seen 里找 11 —— 表还是空的，什么也没有。
    need: 11
    tone: warn
  - line: 9
    caption: 把 2 → 0 记进表里，留给后面的数来查。
    map: [[2, 0]]
    visited: [0]
  - line: 3
    caption: i = 1，取出 7。
    pointers: {i: 1}
  - line: 4
    caption: need = 13 − 7 = 6。
    need: 6
  - line: 5
    caption: seen 里只有 2，没有 6。
    need: 6
    tone: warn
  - line: 9
    caption: 记下 7 → 1。
    map: [[2, 0], [7, 1]]
    visited: [0, 1]
  - line: 3
    caption: i = 2，取出 11。
    pointers: {i: 2}
  - line: 4
    caption: need = 13 − 11 = 2 —— 这次 2 在表里。
    need: 2
  - line: 5
    caption: 表中命中 key = 2，对应下标 0。
    need: 2
    tone: ok
    mapHit: 2
  - line: 7
    duration: 2600
    caption: 返回 [0, 2]：下标 0 的 2 加上下标 2 的 11，正好是 13。一次遍历，O(n)。
    tone: ok
    mapHit: 2
    result: [0, 2]
    visited: [0, 1, 2]
```

## 它为什么能「动」

- **构建期**：`hooks/algo_player.py` 把 `algo-player` 围栏里的 YAML 校验一遍，渲染成静态外壳（代码面板是真的 `<pre>`，步骤数据塞进 `<script type="application/json">`）。
- **运行期**：`theme/js/components/algo-player.js` 只做一件事——把第 N 帧的状态刷到 DOM 上，然后按时间轴换下一帧。数组格子、指针、哈希表行都有 CSS 过渡，所以换帧是「滑过去」而不是「跳过去」。
- **状态继承**：`pointers` / `map` / `visited` / `array` 会一直保留，直到某一帧改写；`need` / `result` / `tone` 只作用于当前帧。写步骤时因此不用每帧重复整张表。

没有第三方动画库，也不吃 WebGL：一份 JSON + 不到 500 行原生 JS，零依赖，gzip 后约 8 KB。

## 换个算法：二分查找

同一个组件，换一份 frames 就能讲别的题——`lo` / `hi` / `mid` 三个指针会自动分到不同颜色。

```algo-player
title: 二分查找 · 折半
meta: LC 704 · C++ · O(log n)
lang: cpp
array: [1, 3, 5, 7, 9, 11]
target: 9
code: |
  int search(vector<int>& a, int target) {
      int lo = 0, hi = (int)a.size() - 1;
      while (lo <= hi) {
          int mid = lo + (hi - lo) / 2;
          if (a[mid] == target) return mid;
          if (a[mid] < target) lo = mid + 1;
          else hi = mid - 1;
      }
      return -1;
  }
frames:
  - line: 2
    duration: 2000
    caption: 在有序数组里找 9。先把整个区间 [0, 5] 圈起来。
    pointers: {lo: 0, hi: 5}
  - line: 4
    caption: mid = 0 + (5 − 0) / 2 = 2，看 a[2] = 5。
    pointers: {lo: 0, hi: 5, mid: 2}
  - line: 6
    caption: 5 < 9，答案只可能在右半边，lo 移到 mid + 1。
    tone: warn
    pointers: {lo: 3, hi: 5}
    visited: [0, 1, 2]
  - line: 4
    caption: 新区间 [3, 5]，mid = 3 + (5 − 3) / 2 = 4，a[4] = 9。
    pointers: {lo: 3, hi: 5, mid: 4}
  - line: 5
    duration: 2600
    caption: a[mid] == target，命中，返回下标 4。三步就砍完了 6 个数。
    tone: ok
    pointers: {lo: 3, hi: 5, mid: 4}
    result: [4]
    visited: [0, 1, 2, 3]
```

## 在笔记里怎么用

在任意 `.md` 里顶格写一个 `algo-player` 围栏（三个反引号 + 语言名），里面是 YAML：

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
