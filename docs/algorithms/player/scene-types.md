---
title: 图解播放器 · 树 / 链表 / 图 / 复杂图
---

# 图解播放器 · 树 / 链表 / 图 / 复杂图

同一个 `diagram-player`，换 `view` 就能画数据结构、存储层次、页表这类系统图。场景在构建期算好布局，运行期只切换高亮和字幕。

## 二叉树 · 层序遍历

`view: tree`：节点用 `parent` 表示父子关系，不需要写坐标；构建期按叶子顺序自动布局。

```diagram-player
demo: tree-bfs
```

## 链表 · 顺序遍历

`view: list`：用 `order` 给节点排序，布局就是一条水平链。

```diagram-player
demo: list-reverse
```

## 图 · BFS

`view: graph`：用 `nodes` + `edges` 描述；没有坐标时自动做圆形布局。

```diagram-player
demo: graph-bfs
```

## 非算法 · 存储层次

不只是算法。把「SSD → 内存 → Cache → 寄存器」当成一条有向链，用 `view: graph` 加显式坐标，就能复用同一套播放器。

```diagram-player
demo: storage-hierarchy
```

节点只放名称，容量/延迟写在 `caption` 里，避免把卡片撑爆；`visited` 表示“已经流到这一层”，`edges` 表示这一帧正在搬运的数据。

## 复杂图解 · 页表与物理内存

表格 + 跨列箭头 + 分组无法用 `graph` 的节点模型表达，这里用 `view: board`：元素显式给坐标，箭头锚到表格行/栈的行，帧只负责高亮。

```diagram-player
demo: page-table
```

`table` 的每一行会自动得到 `表id:行号` 的 focus id，例如 `pt_i:0`；箭头用 `from/to` 指向 `{id, row, side}`，高亮时把行、内存页和箭头一起点亮。

## 复杂图解 · Page hit / Page fault

同一个 `board` 也能画带虚线分组、方框和编号流程的系统图。下面两张分别演示命中与缺页。

### Page hit

```diagram-player
demo: page-hit
```

### Page fault

```diagram-player
demo: page-fault
```

`group` 画 `CPU chip` 虚线框，`box` 画 Processor / MMU / Cache / Disk，`arrow` 用 `via` 控制拐点。帧的 `focus` 可以同时点亮方框和箭头。

出错时给帧加 error: [id]：对应行/方框/箭头会变红，并在旁边显示 ✕。例如 Page fault 第二帧把无效的 PTE 返回箭头标成 error: [a3]。

## 镜头

`board` 默认根据当前帧的 `focus` / `error` 自动聚焦：把相关行、方框和箭头算成一个包围盒，留出边距后缩放过去。

右上角有镜头控制：

- `−` / `+`：手动缩放
- 百分数：当前缩放比例
- `重置`：回到整张画布

如果某一帧需要固定视角，可以写显式镜头：

```yaml
camera: {x: 160, y: 80, width: 700, height: 380}
```

## 帧怎么写

树 / 链表 / 图共用同一套帧字段：

- `active`：当前操作的节点
- `visited`：已访问节点，省略会继承上一帧；写 `[]` 清空
- `result`：结果节点
- `edges`：当前高亮的边，写成 `[[from, to], ...]`
- `caption` / `tone` / `duration`：字幕、语气、停留时间

```yaml
view: tree
nodes:
  - {id: A, label: "4"}
  - {id: B, label: "2", parent: A}
frames:
  - active: [A]
    caption: 访问根节点
  - active: [B]
    visited: [A]
    edges: [[A, B]]
    caption: 进入左子树
```

> 树不要写坐标；图可以写 `x` / `y`，也可以省略让构建期自动排成圆。
