---
title: AcWing 算法进阶班
---

!!! tip "AcWing 算法进阶课"
    *64 个知识点 · 21 周 · 每天 3–4h · 5 次章测 + 总测*

    课程：[AcWing 算法进阶课](https://www.acwing.com/activity/content/introduction/16/) ｜ 方法、五步法与验收见 [进阶班 · 学习法](acwing-advanced/00_Study_Plan.md)。

    题号前缀：**AcW** = AcWing，**LC** = LeetCode，**P** = 洛谷，**BM** = 牛客。
    每个知识点右侧的 **❌ 可以直接点**，标记完成；进度存在本机浏览器，刷新不丢。

!!! warning "开始之前"
    进阶班默认 [基础班](Acwing-Basic.md) 已经过关：快排 / 归并 / 二分 / 前缀和 / 并查集 / 堆 / 最短路 / MST / 背包 / 线性 DP 都能白纸写。
    没过的先回去补，否则进阶班只会变成“抄代码”。
    本表按 **2027-02-16 开始** 排（基础班 2/15 结束），可以整体前后平移。

## 21 周总览 {#overview}

| 阶段 | 周 | 内容 | 验收 |
|---|---|---|---|
| 一 · DP | W1‑W6 | 数字三角形 / LIS / 背包 / 状态机 / 状压 / 区间 / 树形 / 数位 / 单调队列 / 斜率 | 章测 1 |
| 二 · 搜索 | W7‑W9 | BFS 七个模型 + DFS 六个模型 | 章测 2 |
| 三 · 图论 | W10‑W14 | 最短路 / Floyd / MST / 负环 / 差分约束 / LCA / SCC / 双连通 / 二分图 / 欧拉 / 拓扑 | 章测 3 |
| 四 · 数据结构 | W15‑W17 | 并查集 / 树状数组 / 线段树 / 可持久化 / Treap / AC 自动机 | 章测 4 |
| 五 · 数学 | W18‑W20 | 数论 / 同余 / 矩阵 / 组合 / 高斯 / 容斥 / 概率期望 / 博弈 | 章测 5 |
| 六 · 基础 | W20‑W21 | 位运算 / 递归 / 前缀和差分 / 二分 / 排序 / RMQ | 总测 |

## 周计划 {#schedule}

| 周次 | 日期 | 本周内容 | 验收 |
|---|---|---|---|
| W1 | 2/16‑21 | 第1章 · 1.1 数字三角形、1.2 LIS | 各 2 题 + 笔记 |
| W2 | 2/22‑28 | 第1章 · 1.3 背包（上）：01 / 完全 / 多重 | 3 个模板 |
| W3 | 3/1‑7 | 第1章 · 1.3 背包（下）：分组 / 二维费用 / 方案数；1.4 状态机 | 各 2 题 |
| W4 | 3/8‑14 | 第1章 · 1.5 状压 DP、1.6 区间 DP | 各 2 题 |
| W5 | 3/15‑21 | 第1章 · 1.7 树形 DP、1.8 数位 DP | 各 2 题 |
| W6 | 3/22‑28 | 第1章 · 1.9 单调队列优化、1.10 斜率优化 | 章测 1 |
| W7 | 3/29‑4/4 | 第2章 · 2.1 BFS、2.1.1–2.1.4 | 4 个模型 |
| W8 | 4/5‑11 | 第2章 · 2.1.5–2.1.7、2.2 DFS、2.2.1–2.2.2 | 6 个模型 |
| W9 | 4/12‑18 | 第2章 · 2.2.3–2.2.6 剪枝 / 迭代加深 / 双向 DFS / IDA* | 章测 2 |
| W10 | 4/19‑25 | 第3章 · 3.1.1–3.1.3 建图 / 综合 / 扩展、3.2 Floyd | 建图 3 题 |
| W11 | 4/26‑5/2 | 第3章 · 3.3.1–3.3.2 MST、3.4 SPFA 负环 | MST + 负环 |
| W12 | 5/3‑9 | 第3章 · 3.5 差分约束、3.6 LCA、3.7 SCC | 各 2 题 |
| W13 | 5/10‑16 | 第3章 · 3.8 双连通、3.9 二分图、3.10 欧拉 | 各 2 题 |
| W14 | 5/17‑23 | 第3章 · 3.11 拓扑排序 | 章测 3 |
| W15 | 5/24‑30 | 第4章 · 4.1 并查集、4.2 树状数组、4.3.1 线段树（一） | 3 个模板 |
| W16 | 5/31‑6/6 | 第4章 · 4.3.2 线段树（二）、4.4 可持久化 | 扫描线 + 主席树 |
| W17 | 6/7‑13 | 第4章 · 4.5 Treap、4.6 AC 自动机 | 章测 4 |
| W18 | 6/14‑20 | 第5章 · 5.1–5.6 筛质数 / 分解 / 快速幂 / 约数 / phi / 同余 | 数论复习 |
| W19 | 6/21‑27 | 第5章 · 5.7 矩阵、5.8 组合计数、5.9 高斯、5.10 容斥 | 各 2 题 |
| W20 | 6/28‑7/4 | 第5章 · 5.11 概率期望、5.12 博弈；6.1 位运算、6.2 递归 | 章测 5 |
| W21 | 7/5‑11 | 第6章 · 6.3 前缀和差分、6.4 二分、6.5 排序、6.6 RMQ | 总测 |

> 节奏：周二–周五 3.5h、周六周日 4h、周一 2.5h 回炉（错题 + 2 个模板）。
> 章测当天不排新课；落后先吃周一的缓冲，不要砍 `L0/L1`。

## 章节导航 {#chapters}

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 1 章 · 动态规划<span class="collapsible-count">(10)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-triangle" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.1 数字三角形模型 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-lis" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.2 最长上升子序列模型 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-knapsack" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.3 背包模型 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-state-machine" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.4 状态机模型 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-bitmask" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.5 状态压缩DP · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-interval" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.6 区间DP · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-tree" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.7 树形DP · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-digit" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.8 数位DP · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-monotone-queue" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.9 单调队列优化的DP问题 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/01_Dynamic_Programming/#dp-slope" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.10 斜率优化的DP问题 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 2 章 · 搜索<span class="collapsible-count">(15)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-advanced/02_Search/#bfs" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.1 BFS · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#bfs-flood-fill" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.1.1 Flood Fill · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#bfs-shortest" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.1.2 最短路模型 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#bfs-multi-source" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.1.3 多源BFS · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#bfs-min-steps" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.1.4 最小步数模型 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#bfs-0-1" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.1.5 双端队列广搜 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#bfs-bidirectional" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.1.6 双向广搜 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#bfs-a-star" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.1.7 A* · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#dfs" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.2 DFS · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#dfs-connectivity" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.2.1 连通性模型 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#dfs-order" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.2.2 搜索顺序 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#dfs-pruning" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.2.3 剪枝与优化 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#dfs-iddfs" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.2.4 迭代加深 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#dfs-bidirectional" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.2.5 双向DFS · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/02_Search/#dfs-ida-star" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.2.6 IDA* · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 3 章 · 图论<span class="collapsible-count">(14)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-advanced/03_Graph_Theory/#graph-build" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.1.1 单源最短路的建图方式 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#graph-app" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.1.2 单源最短路的综合应用 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#graph-ext" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.1.3 单源最短路的扩展应用 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#floyd" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.2 floyd算法及其变形 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#mst-basic" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.3.1 最小生成树的典型应用 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#mst-ext" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.3.2 最小生成树的扩展应用 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#spfa-negative" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.4 SPFA求负环 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#diff-constraints" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.5 差分约束 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#lca" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.6 最近公共祖先 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#scc" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.7 有向图的强连通分量 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#bcc" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.8 无向图的双连通分量 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#bipartite" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.9 二分图 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#euler" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.10 欧拉回路和欧拉路径 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/03_Graph_Theory/#topo" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.11 拓扑排序 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 4 章 · 高级数据结构<span class="collapsible-count">(7)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-advanced/04_Advanced_Data_Structures/#dsu" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.1 并查集 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/04_Advanced_Data_Structures/#fenwick" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.2 树状数组 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/04_Advanced_Data_Structures/#segtree-1" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.3.1 线段树（一） · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/04_Advanced_Data_Structures/#segtree-2" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.3.2 线段树（二） · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/04_Advanced_Data_Structures/#persistent" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.4 可持久化数据结构 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/04_Advanced_Data_Structures/#treap" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.5 平衡树——Treap · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/04_Advanced_Data_Structures/#ac-automaton" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.6 AC自动机 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 5 章 · 数学知识<span class="collapsible-count">(12)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-advanced/05_Mathematics/#primes" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.1 筛质数 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#factorize" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.2 分解质因数 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#fast-pow" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.3 快速幂 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#divisors" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.4 约数个数 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#euler-phi" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.5 欧拉函数 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#congruence" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.6 同余 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#matrix" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.7 矩阵乘法 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#combinatorics" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.8 组合计数 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#gauss" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.9 高斯消元 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#inclusion-exclusion" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.10 容斥原理 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#probability" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.11 概率与数学期望 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/05_Mathematics/#game-theory" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.12 博弈论 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 6 章 · 基础算法<span class="collapsible-count">(6)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-advanced/06_Basic_Algorithms/#bitwise" class="collapsible-item">
            <span><span class="item-icon">📖</span>6.1 位运算 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/06_Basic_Algorithms/#recursion" class="collapsible-item">
            <span><span class="item-icon">📖</span>6.2 递归 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/06_Basic_Algorithms/#prefix-diff" class="collapsible-item">
            <span><span class="item-icon">📖</span>6.3 前缀和与差分 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/06_Basic_Algorithms/#binary-search" class="collapsible-item">
            <span><span class="item-icon">📖</span>6.4 二分 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/06_Basic_Algorithms/#sorting" class="collapsible-item">
            <span><span class="item-icon">📖</span>6.5 排序 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-advanced/06_Basic_Algorithms/#rmq" class="collapsible-item">
            <span><span class="item-icon">📖</span>6.6 RMQ · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

