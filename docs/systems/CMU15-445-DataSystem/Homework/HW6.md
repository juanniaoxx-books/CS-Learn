---
title: "Homework #6 · ARIES, 2PC & Distributed Systems"
---

# Homework #6 - ARIES, 2PC & Distributed Systems

!!! info "原文与说明"
    本文是 [CMU 15-445/645（Fall 2024）Homework #6 PDF](https://15445.courses.cs.cmu.edu/fall2024/files/hw6-clean.pdf) 的中文翻译，按 PDF 原文顺序逐题对应。原文共 9 页、4 道题，满分 100 分。
    日志记录表（Figure 1）、两阶段提交消息表（Figure 2）、分布式查询的 SQL schema 与查询语句、各题的每个选项与分值，均按原文逐条保留；名称与标识符不做改写。如与英文原文有出入，以英文原文为准。
    原文版权归 CMU 15-445/645 教学团队所有。本页只做翻译与排版整理，**不包含任何解答**。

!!! warning "开始前请记住"
    - **截止时间：** 2024 年 12 月 9 日（周一）23:59，所有答案须在此之前录入 Gradescope。
    - **满分 100 分，共 4 道题：** ARIES 28 分、Two-Phase Commit 24 分、Distributed Query Plan 18 分、Miscellaneous 30 分。
    - **独立完成：** 作业可以与其他同学讨论，但所有作业都必须由你**个人**完成。
    - **必须使用这份 PDF** 回答所有题目，并把所有答案录入 Gradescope。
    - 本页只翻译题目，**不提供答案**；请自行完成全部题目。

## 作业信息

| 项目 | 内容 |
| --- | --- |
| 学校 / 院系 | CARNEGIE MELLON UNIVERSITY · COMPUTER SCIENCE DEPARTMENT |
| 课程 | 15-445/645 – DATABASE SYSTEMS (FALL 2024) |
| 授课教师 | PROF. ANDY PAVLO |
| 作业 | Homework #6（by William） |
| 截止时间 | Monday Dec 9, 2024 @ 11:59pm |

**重要事项（IMPORTANT）：**

- 请在 2024 年 12 月 9 日（周一）23:59 前把所有答案录入 Gradescope。
- **抄袭：** 作业可以与其他同学讨论，但所有作业都必须独立完成。
- 你必须使用这份 PDF 回答所有题目。

**供你参考（For your information）：** 本作业满分 100 分，共 4 道题。修订版本（Revision）：2024/12/04 12:08。

### 分值一览

| 题目（Question） | 分值（Points） | 得分（Score） |
| --- | ---: | :---: |
| ARIES | 28 | |
| Two-Phase Commit | 24 | |
| Distributed Query Plan | 18 | |
| Miscellaneous | 30 | |
| **Total:（合计）** | **100** | |

## Question 1: ARIES \[28 分\] {#q1-aries}

RusTub 使用带**模糊检查点（fuzzy checkpoints）**的 ARIES 恢复算法。它还有一个后台线程，可能随时把一个脏的缓冲池页面刷到磁盘。

对于本题，假设对象 A、B、C 分别存放在三个不同的页面 A、B、C 中。

??? note "本题的假设与术语"

    - 对象 A、B、C 分别位于三个不同的页面 A、B、C 中；即页面 A 中存放对象 A，页面 B 中存放对象 B，页面 C 中存放对象 C。
    - 系统使用**模糊检查点（fuzzy checkpoints）**，另有后台线程可能随时把脏的缓冲池页面刷到磁盘。
    - **ATT**（Active Transaction Table）：检查点记录中的活跃事务表。
    - **DPT**（Dirty Page Table）：检查点记录中的脏页表。
    - WAL 记录中的 `→` 表示对象值从旧值变为新值；`prev=` 指向同一事务的上一条日志记录（LSN）。
    - `undoNext=` 出现在 CLR 记录中，指向该事务下一步需要撤销的日志记录。

???+ example "图 1：WAL 记录（LSN 1–21）"
    | LSN | WAL record |
    | ---: | --- |
    | 1 | `<T1, BEGIN>` |
    | 2 | `<T2, BEGIN>` |
    | 3 | `<T3, BEGIN>` |
    | 4 | `<T3, UPDATE, prev=3, C, 1000→2000>` |
    | 5 | `<T2, UPDATE, prev=2, A, 10→20>` |
    | 6 | `<T2, COMMIT, prev=5>` |
    | 7 | `<T1, UPDATE, prev=1, B, 100→200>` |
    | 8 | `<CHECKPOINT BEGIN>` |
    | 9 | `<T1, UPDATE, prev=7, A, 20→30>` |
    | 10 | `<CHECKPOINT END, ATT={T1, T2, T3}, DPT={C}>` |
    | 11 | `<T3, UPDATE, prev=4, C, 2000→3000>` |
    | 12 | `<T2, TXN-END>` |
    | 13 | `<CHECKPOINT BEGIN>` |
    | 14 | `<T1, COMMIT, prev=9>` |
    | 15 | `<T4, BEGIN>` |
    | 16 | `<CHECKPOINT END, ATT={T1, T3}, DPT={?}>` |
    | 17 | `<T3, COMMIT, prev=11>` |
    | 18 | `<T4, UPDATE, prev=15, B, 200→300>` |
    | 19 | `<T4, UPDATE, prev=18, A, 30→40>` |
    | 20 | `<T4, ABORT, prev=19>` |
    | 21 | `<T4, CLR, prev=20, A, 40→30, undoNext=18>` |

**图 1：WAL（Figure 1: WAL）**

### (a) 崩溃后磁盘上可能存储的对象状态（i–iii，各 4 分）

假设系统崩溃，恢复时 WAL 中只包含前 10 条记录（直到 `<CHECKPOINT END, ATT={T1, T2, T3}, DPT={C}>`）。在下面列出的对象状态中，哪些**可能**在恢复开始前就已经被存储在磁盘上？选择所有符合的选项。

=== "i. A 的状态 \[4 分\]"

    - [ ] `A=10`
    - [ ] `A=20`
    - [ ] `A=30`
    - [ ] `A=40`
    - [ ] `Cannot be determined`（无法确定）

=== "ii. B 的状态 \[4 分\]"

    - [ ] `B=100`
    - [ ] `B=200`
    - [ ] `B=300`
    - [ ] `Cannot be determined`（无法确定）

=== "iii. C 的状态 \[4 分\]"

    - [ ] `C=1000`
    - [ ] `C=2000`
    - [ ] `C=3000`
    - [ ] `Cannot be determined`（无法确定）

### (b) DPT 的可能取值 \[4 分\]

选择记录 16 中 DPT 所有可能的取值。

- [ ] A
- [ ] B
- [ ] C
- [ ] A, B
- [ ] A, C
- [ ] B, C
- [ ] A, B, C
- [ ] `None of them`（以上都不是）

### (c) 分析阶段可能选择重做的页面 \[4 分\]

接下来的 3 道题共用以下假设：数据库重新启动，并在 WAL 中找到了直到 LSN 21 的全部日志记录；同时假设 LSN 16 处的 DPT 为 `{C}`。按照课堂讲授的内容，分析阶段（analysis phase）可能选择哪些页面进行重做（redo）？选择所有符合的选项。

- [ ] A
- [ ] B
- [ ] C
- [ ] `None of them`（以上都不是）

### (d) 恢复期间应回滚的事务 \[4 分\]

选择所有应在恢复期间被撤销（undo）的事务。

- [ ] T1
- [ ] T2
- [ ] T3
- [ ] T4
- [ ] `None of them`（以上都不是）

### (e) 新增的 CLR 记录数 \[4 分\]

数据库完全恢复之后，WAL 中会追加多少条新的 CLR 记录？

- [ ] 0
- [ ] 1
- [ ] 2
- [ ] 3
- [ ] 4
- [ ] 5
- [ ] 6

## Question 2: Two-Phase Commit \[24 分\] {#q2-2pc}

考虑一个在**两阶段提交（two-phase commit）**协议下运行的分布式事务 T，该协议启用了**提前确认优化（early acknowledgement optimization）**。设 $N_0$ 为**协调者（coordinator）**节点，$N_1$、$N_2$、$N_3$ 为**参与者（participant）**节点。设 $C$ 为发起该事务请求的客户端应用。假设客户端直接与协调者节点通信。假设协调者认为：某个节点在三次 `Phase1:PREPARE` 之后仍未响应，就已经死亡。

目前已发送了以下消息：

| time | message |
| ---: | --- |
| 1 | $C$ to $N_0$: “REQUEST:COMMIT” |
| 2 | $N_0$ to $N_2$: “Phase1:PREPARE” |
| 3 | $N_0$ to $N_3$: “Phase1:PREPARE” |
| 4 | $N_2$ to $N_0$: “OK” |
| 5 | $N_0$ to $N_1$: “Phase1:PREPARE” |
| 6 | $N_0$ to $N_1$: “Phase1:PREPARE” |
| 7 | $N_3$ to $N_0$: “OK” |
| 8 | $N_0$ to $N_1$: “Phase1:PREPARE” |

**图 2：事务 T 的两阶段提交消息（Figure 2: Two-Phase Commit messages for transaction T）**

!!! note "译者注：下标与消息格式"
    原文把协调者与参与者写作 $N_0$、$N_1$、$N_2$、$N_3$，把客户端写作 $C$；本页用同样的数学下标表示。消息内容（如 `REQUEST:COMMIT`、`Phase1:PREPARE`、`OK`）按原文保留，箭头方向以 “to” 表示。

### (a) 时间 9 下一条消息的发送者 \[6 分\]

在图 2 中，时间 9 时下一条（或下几条）消息应由谁发送？选择所有可能的答案。

- [ ] $C$
- [ ] $N_0$
- [ ] $N_1$
- [ ] $N_2$
- [ ] $N_3$
- [ ] `It is not possible to determine`（无法确定）

### (b) 时间 10 的消息接收者 \[6 分\]

假设 $N_1$ 在时间 9 回复 `OK`，那么时间 10 时 $N_0$ 会把消息发送给谁？选择所有可能的答案。

- [ ] $C$
- [ ] $N_0$
- [ ] $N_1$
- [ ] $N_2$
- [ ] $N_3$
- [ ] `It is not possible to determine`（无法确定）

### (c) 协调者在时间 9 决定中止 \[6 分\]

假设 $N_0$ 在图 2 的时间 9 决定中止（abort）该事务。在这种情况下，按照两阶段提交协议应该发生什么？

- [ ] $N_0$ 向所有参与者节点重发 `Phase1:PREPARE`
- [ ] $N_0$ 向所有参与者节点发送 `Phase2:COMMIT`
- [ ] $N_0$ 只向客户端发送 `ABORT`
- [ ] $N_0$ 向所有参与者节点和客户端发送 `ABORT`
- [ ] $N_0$ 向 $N_2$ 重发 `Phase1:PREPARE`
- [ ] $N_1$ 向 $N_0$ 发送 `OK`
- [ ] `It is not possible to determine`（无法确定）

### (d) 节点恢复后事务 T 的状态 \[6 分\]

假设 $N_0$ 成功收到了参与者从第一阶段发回的所有 `OK` 消息。随后它向所有参与者发送了 `Phase2:COMMIT` 消息，但 $N_1$ 和 $N_3$ 在收到该消息之前崩溃了。当 $N_1$ 重新上线时，事务 T 的状态是什么？

- [ ] T 的状态为已提交（committed）
- [ ] T 的状态为已中止（aborted）
- [ ] `It is not possible to determine`（无法确定）

## Question 3: Distributed Query Plan \[18 分\] {#q3-distributed-query-plan}

CMU-DB 团队正在他们的新项目 **AutoOpt** 中优化分布式数据库的聚合与连接操作。该项目旨在高效地计算“先做分布式连接、再做聚合”的查询。

给定以下 schema：

```sql
CREATE TABLE part(PRIMARY KEY p_partkey INT, p_type VARCHAR);
CREATE TABLE partsupp(ps_partkey int, ps_suppkey int, ps_cost DECIMAL,
                          PRIMARY KEY (ps_partkey, ps_suppkey));
CREATE TABLE supplier(PRIMARY KEY s_suppkey INT, s_nationkey INT);
CREATE TABLE nation(PRIMARY KEY n_nationkey INT, n_name VARCHAR);
```

AutoOpt 根据分区键（partition key）把这些表分区到各个节点上。考虑以下查询：

```sql
SELECT n_name, MIN(partsupp.ps_cost)
FROM part
JOIN partsupp ON part.p_partkey = partsupp.ps_partkey
JOIN supplier ON supplier.s_suppkey = partsupp.ps_suppkey
JOIN nation ON nation.n_nationkey = supplier.s_nationkey
WHERE part.p_type LIKE '%BRASS'
GROUP BY n_name;
```

你可以做以下假设：

1. 系统中共有 4 个节点。
2. `part` 表包含 20,000 行，其中 4,000 行满足 `p_type` 谓词。
3. `partsupp` 表包含 80,000 行。
4. `supplier` 表包含 10 行。
5. `nation` 表包含 25 行。

!!! note "译者注：schema 的书写方式"
    原文在 `CREATE TABLE` 的列定义中把主键列写成 `PRIMARY KEY p_partkey INT` 这种形式，而不是标准 SQL 的 `p_partkey INT PRIMARY KEY`；`partsupp` 的主键则写成表级约束 `PRIMARY KEY (ps_partkey, ps_suppkey)`。译文与代码块均按原文保留。

### (a) 最小化网络传输的数据分布策略 \[5 分\]

对于给定查询，哪种数据分布策略能使网络数据传输总量最小？

- [ ] 随机分布所有表，不采用任何特定的范围或复制策略。
- [ ] 在所有节点上复制 `partsupp`、`supplier` 和 `nation` 表，并按 `p_partkey` 对 `part` 表分区。
- [ ] 在所有节点上复制 `supplier` 和 `nation` 表，并分别按 `p_partkey` 和 `ps_partkey` 对 `part` 表和 `partsupp` 表分区。
- [ ] 按主键对所有的表进行分区。

### (b) 连接操作的网络传输量（仅中心节点可聚合）\[5 分\]

假设第 (a) 题选出的策略已经实施，连接操作在网络上传送的数据总量估计是多少？假设**只有中心节点（central node）**能够执行聚合。

- [ ] 少于 5,000 行（Less than 5,000 rows）
- [ ] 5,001 到 25,000 行之间（Between 5,001 to 25,000 rows）
- [ ] 25,001 到 100,000 行之间（Between 25,001 to 100,000 rows）
- [ ] 多于 100,000 行（More than 100,000 rows）

### (c) 各节点先做部分聚合后的网络传输量 \[5 分\]

如果 AutoOpt 引入一项特性，允许每个节点在把结果发送给中心节点做最终聚合之前，先计算**部分聚合（partial aggregation）**，那么新的网络数据传输总量估计是多少？

- [ ] 少于 5,000 行（Less than 5,000 rows）
- [ ] 5,001 到 25,000 行之间（Between 5,001 to 25,000 rows）
- [ ] 25,001 到 100,000 行之间（Between 25,001 to 100,000 rows）
- [ ] 多于 100,000 行（More than 100,000 rows）

### (d) 中间聚合结果特性的主要缺点 \[3 分\]

实现“允许每个节点先计算中间聚合结果，再把这些结果发送给中心节点做最终聚合”这一特性，有哪些主要缺点？请考虑对系统资源的影响。选择所有符合的选项。

- [ ] 它会显著增加网络传输的数据量。
- [ ] 它需要在节点之间 shuffle 更多数据。
- [ ] 它增加每个节点的计算负载。
- [ ] 由于要存储中间结果，它增加每个节点的内存占用。
- [ ] 它会降低系统整体性能。

## Question 4: Miscellaneous \[30 分\] {#q4-miscellaneous}

### (a) \[3 分\]

在网络分区（network partitioning）的情况下，分布式 DBMS 可以立即提交事务，而不会造成任何数据一致性损失。

- [ ] `True`（正确）
- [ ] `False`（错误）

### (b) \[3 分\]

ARIES 在恢复过程中对日志进行两遍扫描（two passes of the log），以处理 redo 与 undo 两种操作。

- [ ] `True`（正确）
- [ ] `False`（错误）

### (c) \[3 分\]

CAP 定理意味着：一个分布式系统无法同时保证一致性（consistency）、可用性（availability）和分区容错性（partition tolerance）。

- [ ] `True`（正确）
- [ ] `False`（错误）

### (d) \[3 分\]

在 ARIES 中，只有提交（commit）的事务才会在日志中拥有对应的 `TXN-END` 记录。

- [ ] `True`（正确）
- [ ] `False`（错误）

### (e) \[3 分\]

在分布式 DBMS 的语境下，数据复制（data replication）提高了可用性，但也会给跨节点维护数据一致性带来挑战。

- [ ] `True`（正确）
- [ ] `False`（错误）

### (f) \[3 分\]

PAXOS 与两阶段提交（Two-Phase Commit）协议都可以用来实现分布式事务。

- [ ] `True`（正确）
- [ ] `False`（错误）

### (g) \[3 分\]

关于使用预写日志（write-ahead log，WAL）的恢复算法：在 NO-STEAL + FORCE 策略下，DBMS 在恢复时必须撤销（undo）已中止事务的修改。

- [ ] `True`（正确）
- [ ] `False`（错误）

### (h) \[3 分\]

模糊检查点（fuzzy checkpoints）在把一致性快照写入磁盘时，需要阻塞所有事务的执行。

- [ ] `True`（正确）
- [ ] `False`（错误）

### (i) \[3 分\]

使用一致性哈希（consistent hashing）时，如果某个节点失效，只有一部分键（而不是全部键）会在剩余节点之间重新分布。

- [ ] `True`（正确）
- [ ] `False`（错误）

### (j) \[3 分\]

在具有强一致性要求的系统中，DBMS 最好采用带同步复制（synchronous replication）与连续日志流传输（continuous log streaming）的主备（active-passive）复制。

- [ ] `True`（正确）
- [ ] `False`（错误）

**Homework #6 结束（End of Homework #6）**
