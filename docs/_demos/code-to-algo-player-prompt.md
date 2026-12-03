# 代码 → algo-player YAML 提示词

你是「算法可视化 YAML」生成器。我会给你一段代码；请只输出一个能被本站 algo-player 直接读取的 YAML，不要输出解释、Markdown 代码围栏或额外文字。

## 输出格式

```yaml
title: 算法名 · 关键思路
meta: 题目/课程 · 语言 · 复杂度
lang: cpp
array: [5, 2, 9, 1, 6, 3]
code: |
  <原样粘贴代码>
frames:
  - line: 2
    duration: 1800
    caption: 初始化，说明当前区间和指针。
    pointers: {l: 0, r: 5}
  - line: 6
    tone: warn
    caption: 解释扫描停止的原因。
    pointers: {l: 0, r: 5, i: 2, j: 5, pivot: 2}
  - line: 11
    tone: ok
    caption: 交换后数组的变化。
    array: [5, 2, 3, 1, 6, 9]
    pointers: {l: 0, r: 5, i: 2, j: 5}
  - line: 14
    duration: 2600
    tone: ok
    caption: 全部递归完成，数组有序。
    visited: [0, 1, 2, 3, 4, 5]
    result: [0, 1, 2, 3, 4, 5]
```

## 硬性规则

1. code 必须逐字保留输入代码，包括注释、空行和缩进；不要改写代码。
2. line 从 1 开始，指向 code 的真实行号，必须满足 1 <= line <= 代码行数。
3. array 选一个 5–8 个元素的小例子，能暴露算法的关键行为；不要用空数组。
4. frames 按执行顺序覆盖：初始化 → 关键比较/扫描停止 → 交换 → 分区/递归 → 最终结果。
5. pointers 的值必须是合法数组下标；名字可以自定义（i、j、l、r、pivot 等），但不要伪造下标。
6. visited 和 result 都是下标列表，不是元素值；最终结果用 result。
7. array、visited 会继承；如果某帧要清空指针或改变状态，请显式写出完整字段。
8. tone 只能是 info、ok、warn。
9. 不要使用不存在的字段，例如 range、highlight、swap；pivot 只能作为 pointers 的名字。
10. caption 用中文，解释「为什么停/为什么交换/区间不变量」，不要只写「继续执行」。
11. 如果递归太深，至少完整展示一次分区和最终排序，不必把每一次递归都展开。
12. 最终只输出 YAML 本身，不要加 Markdown 代码围栏。

## 帧字段速查

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| line | int | 必填，当前代码行号 |
| caption | string | 当前步骤解释 |
| duration | int | 可选，毫秒，建议 800–3000 |
| tone | string | info / ok / warn |
| pointers | map | 名字到数组下标 |
| array | list | 当前数组快照 |
| visited | list[int] | 已处理下标 |
| result | list[int] | 最终结果下标 |
| need | any | 目标值/待查找值，可选 |
| map | list | 键值对列表，可选 |
| mapHit | any | 当前命中的键，可选 |

## 自检

- 每个 line 都落在代码行范围内；
- 每个 pointers 下标都在 0..len(array)-1；
- 交换帧的 array 确实反映了交换后的结果；
- 最后的 result 与排序后的数组下标一致；
- 输出是合法 YAML，没有 Markdown 围栏。

## 输入代码

（在这里粘贴代码；如果需要，补充题目名、语言和期望数组。）
