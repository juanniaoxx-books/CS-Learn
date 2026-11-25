---
title: AcWing 算法基础班
---

!!! tip "AcWing 算法基础课"
    *45h 视频 · 47 个知识点 · 12 周（2026-11-24 → 2027-02-15）*

    每天 2 小时（周二–周五 2h ｜ 周六周日 3h ｜ 周一 2h 回炉）；**必做 189 题 · 选做 87 题 · 38 个 ★ 模板 · 8 次章测试**。
    课程：[AcWing 算法基础课](https://www.acwing.com/activity/content/11/) ｜ 方法、题单规则与笔记模板见 [学习法与验收](acwing-basic/00_Method_and_Review.md)。

    进阶班：[AcWing 算法进阶班](Acwing-Advanced.md)（基础班过关后再开）

    题号前缀：**AcW** = AcWing，**LC** = LeetCode，**P** = 洛谷，**BM** = 牛客。
    下面每个知识点右侧的 **❌ 可以直接点**，标记完成；进度存在本机浏览器，刷新不丢。

!!! note "题单图例"
    `L0` 模板（≤15min）· `L1` 应用（20–30min）· `L2` 变形（35–45min）· `L3` 选做（50min+）
    `≡` 同一题换 OJ，只做第一个 · `↻` 二刷，必须换解法 · 规则见[题单的四层梯度](acwing-basic/00_Method_and_Review.md#problem-tiers)。

## 12 周日程 {#schedule}

<div class="schedule-wrapper">
<table class="schedule-table schedule-table--fluid">
  <thead>
    <tr><th>日期</th><th>学习内容与任务</th><th>当日必做 · 时长</th></tr>
  </thead>
  <tbody>
    <tr class="week-separator"><td colspan="3"><span>⚡ W1</span> 11/24–11/30 · 第 1 章 A：排序 / 二分 · 主计划：开课前 · 验收：快排 / 归并 / 二分模板</td></tr>
    <tr><td>第1天 · 二</td><td><span class="schedule-chap">1.1</span> 快排：分区不变量与边界</td><td>AcW 785、AcW 786、LC 75 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第2天 · 三</td><td><span class="schedule-chap">1.1 → 1.2</span> 快速选择；归并模板与逆序对</td><td>LC 215、AcW 787、AcW 788 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第3天 · 四</td><td><span class="schedule-chap">1.2 → 1.3</span> 翻转对；二分两套边界</td><td>LC 493、LC 704、AcW 789 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第4天 · 五</td><td><span class="schedule-chap">1.3</span> 二分的三种用法</td><td>P2249、AcW 790、LC 875 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第5天 · 六</td><td><span class="schedule-chap">1.3 → 1.4</span> 二分答案；高精度加减</td><td>P2678、AcW 791、AcW 792 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第6天 · 日</td><td><span class="schedule-chap">1.4</span> 高精乘除与字符串运算</td><td>AcW 793、AcW 794、LC 415、LC 43 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第7天 · 一</td><td><span class="schedule-chap">回炉</span> 默写快排 / 归并 / 二分 + 错题</td><td>错题 + 模板默写 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">回炉</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W2</span> 12/01–12/07 · 第 1 章 B：高精度 / 前缀和 / 双指针 / 离散化 / 区间合并 · 主计划：W1 代码手感 · 验收：第 1 章测试</td></tr>
    <tr><td>第8天 · 二</td><td><span class="schedule-chap">1.5</span> 前缀和与差分模板</td><td>AcW 795、AcW 796、AcW 797、AcW 798 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第9天 · 三</td><td><span class="schedule-chap">1.5 → 1.6</span> 前缀和 + 哈希；双指针入门</td><td>LC 560、LC 1094、AcW 799 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第10天 · 四</td><td><span class="schedule-chap">1.6</span> 滑窗与相向双指针</td><td>AcW 800、AcW 2816、LC 209、LC 11 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第11天 · 五</td><td><span class="schedule-chap">1.7</span> 位运算四件套</td><td>AcW 801、LC 136、LC 260、LC 338 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第12天 · 六</td><td><span class="schedule-chap">1.8</span> 离散化</td><td>AcW 802、LC 1331、P1496 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第13天 · 日</td><td><span class="schedule-chap">1.9</span> 区间合并</td><td>AcW 803、LC 57、P2434 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第14天 · 一</td><td><span class="schedule-chap">章测</span> 第 1 章测试 + 回炉</td><td>章测 + 回炉 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-hard">章测</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W3</span> 12/08–12/14 · 第 2 章 A：链表 / 栈队列 · 主计划：W2 数据结构 · 验收：反转链表 + LRU</td></tr>
    <tr><td>第15天 · 二</td><td><span class="schedule-chap">2.1</span> 数组模拟单 / 双链表与设计链表</td><td>AcW 826、AcW 827、LC 707、LC 206 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第16天 · 三</td><td><span class="schedule-chap">2.1</span> 反转、删除与链表归并</td><td>LC 19、LC 92、LC 148 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第17天 · 四</td><td><span class="schedule-chap">2.1</span> 快慢指针与 K 组翻转</td><td>LC 142、LC 25 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第18天 · 五</td><td><span class="schedule-chap">2.1 → 2.2</span> LRU；栈 / 队列模拟</td><td>LC 146、AcW 828、AcW 829 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第19天 · 六</td><td><span class="schedule-chap">2.2</span> 单调栈与单调队列</td><td>AcW 830、AcW 154、LC 20 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第20天 · 日</td><td><span class="schedule-chap">2.2</span> 最小栈与每日温度</td><td>LC 155、LC 739 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第21天 · 一</td><td><span class="schedule-chap">回炉</span> 链表 / 栈队列模板 + 错题</td><td>错题 + 模板默写 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">回炉</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W4</span> 12/15–12/21 · 第 2 章 B：KMP / Trie / 并查集 · 主计划：W3 现代特性 · 验收：并查集 + KMP</td></tr>
    <tr><td>第22天 · 二</td><td><span class="schedule-chap">2.2 → 2.3</span> 柱状图最大矩形；KMP 入门</td><td>LC 84、AcW 831 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第23天 · 三</td><td><span class="schedule-chap">2.3</span> KMP 应用：周期与循环节</td><td>LC 459、P4391 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第24天 · 四</td><td><span class="schedule-chap">2.4</span> Trie 与 01-Trie</td><td>AcW 835、LC 208、LC 211 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第25天 · 五</td><td><span class="schedule-chap">2.4 → 2.5</span> 01-Trie 最大异或；并查集</td><td>AcW 143、AcW 836、AcW 837 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第26天 · 六</td><td><span class="schedule-chap">2.5</span> 并查集应用</td><td>LC 547、LC 990 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第27天 · 日</td><td><span class="schedule-chap">2.5</span> 种类并查集；离散化 + 并查集</td><td>AcW 240、P1955 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第28天 · 一</td><td><span class="schedule-chap">回炉</span> 并查集 / Trie 模板 + 错题</td><td>错题 + 模板默写 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">回炉</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W5</span> 12/22–12/28 · 第 2 章 C：堆 / Hash / STL · 主计划：W4 Linux · 验收：第 2 章测试</td></tr>
    <tr><td>第29天 · 二</td><td><span class="schedule-chap">2.6</span> 手写堆与 top-k</td><td>AcW 838、LC 347、↻ LC 215 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第30天 · 三</td><td><span class="schedule-chap">2.6</span> 多路归并与对顶堆</td><td>LC 23、LC 295 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第31天 · 四</td><td><span class="schedule-chap">2.7</span> 哈希表：拉链 / 开放寻址</td><td>AcW 840、AcW 841、LC 1 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第32天 · 五</td><td><span class="schedule-chap">2.7</span> 哈希应用</td><td>LC 49、P1102、LC 128 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第33天 · 六</td><td><span class="schedule-chap">2.8 + 章测</span> STL 选型自查；第 2 章测试</td><td>章测 + 回炉 <span class="schedule-lab">3h</span> <span class="schedule-badge badge-hard">章测</span></td></tr>
    <tr><td>第34天 · 日</td><td><span class="schedule-chap">3.1</span> DFS 回溯：全排列与 N 皇后</td><td>AcW 842、AcW 843、AcW 844 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第35天 · 一</td><td><span class="schedule-chap">回炉</span> DFS / BFS 模板 + 错题</td><td>错题 + 模板默写 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">回炉</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W6</span> 12/29–01/04 · 第 3 章 A：DFS / BFS / 拓扑 · 主计划：W5 项目启动 · 验收：DFS + 拓扑</td></tr>
    <tr><td>第36天 · 二</td><td><span class="schedule-chap">3.1</span> 网格 DFS / BFS 与多源 BFS</td><td>LC 200、LC 39、LC 994 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第37天 · 三</td><td><span class="schedule-chap">3.1 → 3.2</span> 状态 BFS；邻接表与树 DFS</td><td>AcW 845、AcW 846 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第38天 · 四</td><td><span class="schedule-chap">3.2</span> 拓扑排序与 DAG 计数</td><td>AcW 848、LC 210 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第39天 · 五</td><td><span class="schedule-chap">3.2 → 3.3.1</span> 拓扑应用；Dijkstra 朴素 / 堆</td><td>P4017、AcW 849、AcW 850 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第40天 · 六</td><td><span class="schedule-chap">3.3.1</span> Dijkstra 应用与变形</td><td>LC 743、P1629、LC 1631 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第41天 · 日</td><td><span class="schedule-chap">3.3.2</span> Bellman-Ford 与 SPFA</td><td>AcW 853、AcW 851、AcW 852 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第42天 · 一</td><td><span class="schedule-chap">回炉</span> 最短路模板 + 错题</td><td>错题 + 模板默写 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">回炉</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W7</span> 01/05–01/11 · 第 3 章 B：最短路 / MST / 二分图 · 主计划：W6 HTTP · 验收：Dijkstra 堆优化 30min</td></tr>
    <tr><td>第43天 · 二</td><td><span class="schedule-chap">3.3.2 → 3.3.3</span> SPFA 判负环；Floyd 入门</td><td>AcW 854、LC 1334、P2419 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第44天 · 三</td><td><span class="schedule-chap">3.3.3 → 3.4</span> Floyd 加点；Prim</td><td>P1119、AcW 858 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第45天 · 四</td><td><span class="schedule-chap">3.4</span> Kruskal 与 MST 应用</td><td>AcW 859、LC 1135、P1991 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第46天 · 五</td><td><span class="schedule-chap">3.5</span> 染色法与匈牙利</td><td>AcW 860、LC 785、AcW 861 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第47天 · 六</td><td><span class="schedule-chap">3.5</span> 二分图应用题</td><td>LC 886、P1525 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第48天 · 日</td><td><span class="schedule-chap">章测</span> 第 3 章测试 + 补题</td><td>章测 + 回炉 <span class="schedule-lab">3h</span> <span class="schedule-badge badge-hard">章测</span></td></tr>
    <tr><td>第49天 · 一</td><td><span class="schedule-chap">回炉</span> 图论模板 + 错题</td><td>错题 + 模板默写 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">回炉</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W8</span> 01/12–01/18 · 第 4 章 A：质数 / 约数 / 欧拉 / 快速幂 / 扩欧 / CRT / 高斯 · 主计划：W7 项目深挖 · 验收：第 3 章测试</td></tr>
    <tr><td>第50天 · 二</td><td><span class="schedule-chap">4.1</span> 质数：试除 / 分解 / 筛</td><td>AcW 866、AcW 867、AcW 868、LC 204 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第51天 · 三</td><td><span class="schedule-chap">4.2</span> 约数四件套</td><td>AcW 869、AcW 870、AcW 871、AcW 872、LC 1979 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第52天 · 四</td><td><span class="schedule-chap">4.3</span> 欧拉函数</td><td>AcW 873、AcW 874、P2158 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第53天 · 五</td><td><span class="schedule-chap">4.4</span> 快速幂与逆元</td><td>AcW 875、AcW 876、LC 50 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第54天 · 六</td><td><span class="schedule-chap">4.5 → 4.6</span> 扩欧；线性同余方程</td><td>AcW 877、AcW 878、P1082、AcW 204 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第55天 · 日</td><td><span class="schedule-chap">4.6 → 4.7</span> CRT；高斯消元</td><td>P1495、AcW 883、AcW 884 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第56天 · 一</td><td><span class="schedule-chap">回炉 + 章测</span> 第 4 章测试（上） + 回炉</td><td>章测 + 回炉 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-hard">章测</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W9</span> 01/19–01/25 · 第 4 章 B：组合 / 容斥 / 博弈 + 背包开头 · 主计划：W8 收尾 · 验收：第 4 章测试</td></tr>
    <tr><td>第57天 · 二</td><td><span class="schedule-chap">4.8</span> 四种组合数求法</td><td>AcW 885、AcW 886、AcW 887 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第58天 · 三</td><td><span class="schedule-chap">4.8</span> 高精组合数与 Catalan</td><td>AcW 888、P1044 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第59天 · 四</td><td><span class="schedule-chap">4.9</span> 容斥原理</td><td>AcW 890、LC 1201 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第60天 · 五</td><td><span class="schedule-chap">4.10</span> Nim 与 SG 函数</td><td>AcW 891、AcW 892、AcW 893、LC 292 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第61天 · 六</td><td><span class="schedule-chap">4.10 + 4章测</span> 第 4 章测试（下）；背包开头</td><td>AcW 2、LC 416 <span class="schedule-lab">3h</span> <span class="schedule-badge badge-hard">章测</span></td></tr>
    <tr><td>第62天 · 日</td><td><span class="schedule-chap">5.1.1 → 5.1.2</span> 01 背包计数；完全背包入门</td><td>LC 494、LC 1049、AcW 3、LC 322 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第63天 · 一</td><td><span class="schedule-chap">回炉</span> 数学 / 背包模板 + 错题</td><td>错题 + 模板默写 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">回炉</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W10</span> 01/26–02/01 · 第 5 章 A：背包 / 线性 DP / 区间 DP · 主计划：W9 MySQL · 验收：01 背包 + LIS</td></tr>
    <tr><td>第64天 · 二</td><td><span class="schedule-chap">5.1.2 → 5.1.3</span> 完全背包收尾；多重背包</td><td>LC 518、AcW 4、AcW 5 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第65天 · 三</td><td><span class="schedule-chap">5.1.4</span> 分组背包与依赖背包</td><td>AcW 9、LC 1155、P1064 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第66天 · 四</td><td><span class="schedule-chap">5.2</span> 线性 DP：数字三角形与 LIS</td><td>AcW 898、AcW 895、AcW 896 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第67天 · 五</td><td><span class="schedule-chap">5.2 → 5.3</span> 编辑距离；区间 DP 入门</td><td>AcW 897、AcW 282 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第68天 · 六</td><td><span class="schedule-chap">5.3</span> 环形区间 DP 与戳气球</td><td>P1880、LC 312、LC 516 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第69天 · 日</td><td><span class="schedule-chap">5.4</span> 计数 DP</td><td>AcW 900、LC 70、LC 62、P1057 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第70天 · 一</td><td><span class="schedule-chap">回炉 + 章测</span> 第 5 章测试（上） + 回炉</td><td>章测 + 回炉 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-hard">章测</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W11</span> 02/02–02/08 · 第 5 章 B：计数 / 数位 / 状压 / 树形 · 主计划：W10 八股 · 验收：树形 DP + 状压</td></tr>
    <tr><td>第71天 · 二</td><td><span class="schedule-chap">5.5</span> 数位 DP</td><td>AcW 338、LC 902 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第72天 · 三</td><td><span class="schedule-chap">5.5 → 5.6</span> 数位 DP 收尾；状压入门</td><td>AcW 291、P1879 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第73天 · 四</td><td><span class="schedule-chap">5.6</span> 状压 DP：计数与博弈</td><td>P1896、LC 464 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第74天 · 五</td><td><span class="schedule-chap">5.7</span> 树形 DP：选 / 不选与路径</td><td>AcW 285、LC 543、LC 124 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第75天 · 六</td><td><span class="schedule-chap">5.7</span> 树形 DP：状态与树形背包</td><td>LC 968、P2014 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第76天 · 日</td><td><span class="schedule-chap">5.8</span> 记忆化搜索</td><td>AcW 901、LC 139 <span class="schedule-lab">3h</span></td></tr>
    <tr><td>第77天 · 一</td><td><span class="schedule-chap">回炉 + 章测</span> 第 5 章测试（下） + 回炉</td><td>章测 + 回炉 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-hard">章测</span></td></tr>
    <tr class="week-separator"><td colspan="3"><span>⚡ W12</span> 02/09–02/15 · 第 5 章 C + 第 6 章：贪心 / 复杂度 · 主计划：W11 简历 · 验收：总测试</td></tr>
    <tr><td>第78天 · 二</td><td><span class="schedule-chap">6.1</span> 区间贪心四连</td><td>AcW 905、AcW 908、AcW 906、AcW 907 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第79天 · 三</td><td><span class="schedule-chap">6.1 → 6.2</span> Huffman / 跳跃游戏；复杂度反推</td><td>AcW 148、LC 55 <span class="schedule-lab">2h</span></td></tr>
    <tr><td>第80天 · 四</td><td><span class="schedule-chap">补题</span> 选做与错题：贪心延伸、二分答案同构</td><td>选做 + 错题 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">补题</span></td></tr>
    <tr><td>第81天 · 五</td><td><span class="schedule-chap">补题</span> 选做与错题：状压 / 数位 / 树形</td><td>选做 + 错题 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">补题</span></td></tr>
    <tr><td>第82天 · 六</td><td><span class="schedule-chap">总测</span> 总测试（90min） + 补题</td><td>总测（90min）+ 补题 <span class="schedule-lab">3h</span> <span class="schedule-badge badge-hard">总测</span></td></tr>
    <tr><td>第83天 · 日</td><td><span class="schedule-chap">总回炉</span> 模板总默写 + 错题本</td><td>错题 + 模板默写 <span class="schedule-lab">3h</span> <span class="schedule-badge badge-core">回炉</span></td></tr>
    <tr><td>第84天 · 一</td><td><span class="schedule-chap">总回炉</span> 总复盘：独立 AC 率 / 错题重做率</td><td>错题 + 模板默写 <span class="schedule-lab">2h</span> <span class="schedule-badge badge-core">回炉</span></td></tr>
  </tbody>
</table>
</div>

## 章节进度 {#chapters}

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 1 章 · 基础算法<span class="collapsible-count">(9)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-basic/01_Basic_Algorithms/#quick-sort" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.1 快速排序 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/01_Basic_Algorithms/#merge-sort" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.2 归并排序 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/01_Basic_Algorithms/#binary-search" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.3 二分 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/01_Basic_Algorithms/#big-integer" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.4 高精度 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/01_Basic_Algorithms/#prefix-difference" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.5 前缀和与差分 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/01_Basic_Algorithms/#two-pointers" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.6 双指针 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/01_Basic_Algorithms/#bitwise" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.7 位运算 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/01_Basic_Algorithms/#discretization" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.8 离散化 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/01_Basic_Algorithms/#interval-merge" class="collapsible-item">
            <span><span class="item-icon">📖</span>1.9 区间合并 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 2 章 · 数据结构<span class="collapsible-count">(8)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-basic/02_Data_Structures/#linked-list" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.1 链表与邻接表 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/02_Data_Structures/#stack-queue" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.2 栈与队列 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/02_Data_Structures/#kmp" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.3 KMP · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/02_Data_Structures/#trie" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.4 Trie · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/02_Data_Structures/#dsu" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.5 并查集 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/02_Data_Structures/#heap" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.6 堆 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/02_Data_Structures/#hash" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.7 Hash 表 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/02_Data_Structures/#stl" class="collapsible-item">
            <span><span class="item-icon">📖</span>2.8 STL · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 3 章 · 搜索与图论<span class="collapsible-count">(7)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-basic/03_Search_and_Graph/#dfs-bfs" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.1 DFS 与 BFS · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/03_Search_and_Graph/#topo" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.2 树与图的遍历：拓扑排序 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/03_Search_and_Graph/#dijkstra" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.3.1 Dijkstra · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/03_Search_and_Graph/#bellman-ford" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.3.2 Bellman-Ford / SPFA · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/03_Search_and_Graph/#floyd" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.3.3 Floyd · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/03_Search_and_Graph/#mst" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.4 最小生成树 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/03_Search_and_Graph/#bipartite" class="collapsible-item">
            <span><span class="item-icon">📖</span>3.5 二分图 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 4 章 · 数学知识<span class="collapsible-count">(10)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-basic/04_Number_Theory/#primes" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.1 质数 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/04_Number_Theory/#divisors" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.2 约数 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/04_Number_Theory/#euler-phi" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.3 欧拉函数 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/04_Number_Theory/#fast-pow" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.4 快速幂 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/04_Number_Theory/#exgcd" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.5 扩展欧几里得 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/04_Number_Theory/#crt" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.6 中国剩余定理 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/04_Number_Theory/#gauss" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.7 高斯消元 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/04_Number_Theory/#combinatorics" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.8 组合计数 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/04_Number_Theory/#inclusion-exclusion" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.9 容斥原理 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/04_Number_Theory/#game-theory" class="collapsible-item">
            <span><span class="item-icon">📖</span>4.10 简单博弈论 · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 5 章 · 动态规划<span class="collapsible-count">(11)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-basic/05_Dynamic_Programming/#knapsack-01" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.1.1 01 背包 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#knapsack-complete" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.1.2 完全背包 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#knapsack-multiple" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.1.3 多重背包 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#knapsack-group" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.1.4 分组 / 依赖背包 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#linear-dp" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.2 线性 DP · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#interval-dp" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.3 区间 DP · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#counting-dp" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.4 计数类 DP · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#digit-dp" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.5 数位统计 DP · B</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#bitmask-dp" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.6 状态压缩 DP · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#tree-dp" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.7 树形 DP · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/05_Dynamic_Programming/#memo-search" class="collapsible-item">
            <span><span class="item-icon">📖</span>5.8 记忆化搜索 · A</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 6 章 · 贪心与时空复杂度<span class="collapsible-count">(2)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-basic/06_Greedy_and_Complexity/#greedy" class="collapsible-item">
            <span><span class="item-icon">📖</span>6.1 贪心 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="../acwing-basic/06_Greedy_and_Complexity/#complexity" class="collapsible-item">
            <span><span class="item-icon">📖</span>6.2 时空复杂度 · S</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">🧪</span>学习法与验收<span class="collapsible-count">(6)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="../acwing-basic/00_Method_and_Review/#time-budget" class="collapsible-item">
            <span><span class="item-icon">📖</span>每天 2h 从哪来、怎么切</span>
        </a>
        <a href="../acwing-basic/00_Method_and_Review/#problem-tiers" class="collapsible-item">
            <span><span class="item-icon">📖</span>题单的四层梯度</span>
        </a>
        <a href="../acwing-basic/00_Method_and_Review/#dedupe" class="collapsible-item">
            <span><span class="item-icon">📖</span>一道题只出现一次：去重与二刷</span>
        </a>
        <a href="../acwing-basic/00_Method_and_Review/#note-template" class="collapsible-item">
            <span><span class="item-icon">📖</span>笔记模板</span>
        </a>
        <a href="../acwing-basic/00_Method_and_Review/#tests" class="collapsible-item">
            <span><span class="item-icon">📖</span>八次章测试</span>
        </a>
        <a href="../acwing-basic/00_Method_and_Review/#fallback" class="collapsible-item">
            <span><span class="item-icon">📖</span>降级与调整</span>
        </a>
    </div>
</div>
