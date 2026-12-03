---
title: "Homework #2 · Slotted Pages, Storage Models & Compression"
---

# Homework #2 - Slotted Pages, Storage Models & Compression

:::intro
**时间**：20261201(开始) ～
:::


!!! info "原文与说明"
    本文是 [Carnegie Mellon University 15-445/645 Database Systems（Fall 2024）Homework #2](https://15445.courses.cs.cmu.edu/fall2024/) 的中文翻译。原文标题页信息：Carnegie Mellon University，Computer Science Department，15-445/645 – Database Systems（Fall 2024），授课教师 **Prof. Andy Pavlo**，Homework #2（by William and Prashanth），修订版本 2024/09/12 13:53，全文共 5 页。

    原文满分 **100 分**、共 **3 道题**，涉及槽页存储与日志结构存储、存储模型（DSM/NSM）以及数据库压缩。译文保留全部题干、小问、分值、假设、SQL 与选项；**本文不提供任何答案**。如译文与英文原文有出入，以英文原文为准。

!!! warning "开始前请记住"
    - **截止时间：** 2024 年 9 月 22 日（周日）11:59pm（即 23:59）。所有答案必须在此之前录入 Gradescope。
    - **满分与题量：** 满分 **100 分**，共 **3 道题**。
    - **参考用时：** 约 4–6 小时，其中每题约 1–1.5 小时。
    - **独立性：** 作业可以与同学讨论，但所有作业都必须**独立完成**（individual work）；原文明确禁止抄袭。

## 作业说明

本次作业满分 **100 分**，共 **3 道题**，题目与分值如下表所示。原文给出的预计用时约为 **4–6 小时**（每题约 1–1.5 小时）。

| 题目 | 主题 | 分值 | 得分 |
| :--- | :--- | ---: | :---: |
| Question 1 | Slotted Pages and Log-Structured | 30 | |
| Question 2 | Storage Models | 35 | |
| Question 3 | Database Compression | 35 | |
| **合计** | | **100** | |

!!! note "关于题干中的选项"
    原文用复选框（☐）标记候选项，译文中统一改写为 Markdown 任务列表 `- [ ]`。因此 `- [ ]` 只表示“这是一个可供选择的选项”，并**不表示**它已被选中或正确。凡出现“选出所有符合的选项”“Select all that apply”之类的题目，**均允许多选**。

## 第 1 题：Slotted Pages 与 Log-Structured \[30 分\]

原文将本题分为三个小问，每个小问 10 分。

=== "(a) 10 分"
    与数据库系统中的槽页存储（slotted-page storage）相关的问题有哪些？选出所有符合的选项。

    - [ ] 碎片化（Fragmentation）
    - [ ] 写放大（Write Amplification）
    - [ ] 随机写增加（Increased Random Writes）
    - [ ] 随机读增加（Increased Random Reads）
    - [ ] 以上都不是（None of the above）

=== "(b) 10 分"
    与数据库系统中的日志结构存储（log-structured storage）相关的问题有哪些？选出所有符合的选项。

    - [ ] 碎片化（Fragmentation）
    - [ ] 写放大（Write Amplification）
    - [ ] 随机写增加（Increased Random Writes）
    - [ ] 随机读增加（Increased Random Reads）
    - [ ] 以上都不是（None of the above）

=== "(c) 10 分"
    现在要求你为一个新系统比较日志结构存储与槽页存储。忽略任何索引以及元数据带来的开销。选出所有正确的说法。

    - [ ] 日志结构存储占用的磁盘空间更少。
    - [ ] 只有日志结构存储支持变长元组（variable length tuples）。
    - [ ] 对于只追加（append-only）负载，两者的性能相当。
    - [ ] 在大量插入/更新/删除之后，只有日志结构存储能从维护（maintenance）中获益。
    - [ ] 日志结构存储不适合内存有限的系统。
    - [ ] 以上说法都不正确。

## 第 2 题：Storage Models \[35 分\]

考虑一个只有一张表的数据库：

$$
E(\texttt{event\_id},\ \texttt{event\_name},\ \texttt{host\_id},\ \texttt{duration},\ \texttt{number\_of\_events})
$$

其中 `event_id` 是主键，所有属性的宽度都相同（定长）。假设 $E$ 有 10,000 个元组，这些元组正好能放进 100 页。你应当忽略该表任何额外的存储开销（例如页头、元组头）。此外，你还应当做如下假设：

???+ note "题目假设（原文全文，默认展开）"

    - DBMS 不保存任何额外的元数据（meta-data）。
    - $E$ 上没有任何索引（包括主键 `event_id` 上的索引）。
    - $E$ 的任何页都还不在内存中。DBMS 可以在内存中存放无限多页。
    - 就内容而言，$E$ 中的元组总是会使每个查询运行得尽可能久，并产生尽可能多的页访问。
    - $E$ 中元组的顺序可以是任意的（在计算 DBMS 可能需要读取的**最小**页数与**最大**页数时请记住这一点，并考虑所有可能的顺序）。

=== "a"
    考虑以下查询：

    ```sql
    SELECT MAX(number_of_events) FROM E
        WHERE duration > 15445 AND host_id == 15645;
    ```

    === "1[5分]"
        假设 DBMS 使用带隐式偏移量（implicit offsets）的分解存储模型（decomposition storage model, DSM）。为回答该查询，DBMS 可能需要从磁盘读取多少页？

        请务必牢记关于 $E$ 表内容的假设。

        - [ ] 1-40
        - [ ] 41-60
        - [ ] 61-80
        - [ ] 81-100
        - [ ] ≥ 101
        - [ ] 无法确定（Not possible to determine）

    === "ii[5分]"
        假设 DBMS 使用 N 元存储模型（N-ary storage model, NSM）。为回答该查询，DBMS 可能需要从磁盘读取多少页？

        请务必牢记关于 $E$ 表内容的假设。

        - [ ] 1-40
        - [ ] 41-60
        - [ ] 61-80
        - [ ] 81-100
        - [ ] ≥ 101
        - [ ] 无法确定（Not possible to determine）

=== "b"
    现在考虑以下查询：
    ```sql
    SELECT event_name, host_id FROM E
        WHERE event_id = 15445 OR event_id = 15645
    ```
    === "1. 使用DBMS"
        假设 DBMS 使用带隐式偏移量（implicit offsets）的分解存储模型（DSM）。
        **α) \[5 分\]** DBMS 为回答该查询，**最少**可能需要从磁盘读取多少页？

        - [ ] 1-3
        - [ ] 4-6
        - [ ] 7-9
        - [ ] 10-100
        - [ ] ≥ 101
        - [ ] 无法确定（Not possible to determine）
        **β) \[5 分\]** DBMS 为回答该查询，**最多**可能需要从磁盘读取多少页？

        - [ ] 1-20
        - [ ] 21-40
        - [ ] 41-60
        - [ ] 61-80
        - [ ] 81-100
        - [ ] ≥ 101
        - [ ] 无法确定（Not possible to determine）
    === "2.使用NSM"
        假设 DBMS 使用 N 元存储模型（NSM）。
        **α) \[5 分\]** DBMS 为回答该查询，**最少**可能需要从磁盘读取多少页？

        - [ ] 1
        - [ ] 2-3
        - [ ] 4-6
        - [ ] 7-9
        - [ ] 10-100
        - [ ] ≥ 101
        - [ ] 无法确定（Not possible to determine）
        **β) \[5 分\]** DBMS 为回答该查询，**最多**可能需要从磁盘读取多少页？

        - [ ] 1
        - [ ] 2-3
        - [ ] 4-6
        - [ ] 7-9
        - [ ] 10-100
        - [ ] ≥ 101
        - [ ] 无法确定（Not possible to determine）

=== "c"
    最后考虑以下查询：
    ```sql
    SELECT event_id FROM E
        WHERE duration = (SELECT MIN(duration) FROM E);
    ```
    假设 DBMS 使用带隐式偏移量（implicit offsets）的分解存储模型（DSM）。
    DBMS 为回答该查询，**最少**可能需要从磁盘读取多少页？

    - [ ] 1-20
    - [ ] 21-40
    - [ ] 41-60
    - [ ] 61-80
    - [ ] 81-100
    - [ ] ≥ 101
    - [ ] 无法确定（Not possible to determine）

## 第 3 题：Database Compression \[35 分\]

=== "(a) 5分"

    假设 DBMS 有一个 `VARCHAR` 列，存储了下列值：

    ```text
    [Museum of Art, Andy Warhol Museum, Museum of Natural History, Children's Museum, Solders & Sailors]
    ```

    在课堂上讨论的字典压缩（dictionary compression）下，下列哪些是该列的有效编码（`uint32`），并且能同时支持点查询（point query）与范围查询（range query）？选出所有有效的编码。

    - [ ] `[3,1,4,2,5]`
    - [ ] `[10,20,30,40,50]`
    - [ ] `[31,15,92,32,196]`
    - [ ] `[32,15,92,31,196]`
    - [ ] `[30,10,40,20,50]`

    ??? note "译注：五个字符串的中文含义（点击展开）"
        下表只为便于理解，题干与选项中的值均保持原文。

        | 英文原值 | 中文含义 |
        | :--- | :--- |
        | Museum of Art | 艺术博物馆 |
        | Andy Warhol Museum | 安迪·沃霍尔博物馆 |
        | Museum of Natural History | 自然历史博物馆 |
        | Children's Museum | 儿童博物馆 |
        | Solders & Sailors | 士兵与水手（原文拼作 `Solders`，疑为 `Soldiers` 的笔误） |

=== "(b) 15分"

    假设 DBMS 想用列式压缩（columnar compression）来压缩表 `R(a)`。下列哪些压缩方案在压缩列 `a` 之前先对表排序**不会**受益？选出所有符合的选项。

    !!! tip "提示（原文 hint）"
        “受益（benefit）”是指该压缩方案在已排序数据上的效果（efficacy）会有所提升。你不应对列的类型或其取值的分布作任何假设。

    - [ ] 游程编码（Run-length Encoding）
    - [ ] 位打包编码（Bit-packing Encoding）
    - [ ] 大部分编码（Mostly Encoding）
    - [ ] 位图编码（Bitmap Encoding）
    - [ ] 增量编码（Delta Encoding）
    - [ ] 字典编码（Dictionary Encoding）
    - [ ] 以上所有方案都不会受益。

=== "(c) 15分"

    一位同事带着一组关于游程编码、增量编码、位图编码和字典编码的真假陈述来找你，希望你帮忙找出其中**正确**的陈述。选出所有符合的选项。

    - [ ] 游程编码对任何整数列都能有效压缩。
    - [ ] 对高基数（high cardinality）列使用位图编码会损害插入与更新。
    - [ ] 增量编码擅长压缩较大的文本值。
    - [ ] 对于只做点查询（point lookup）的工作负载，保序字典编码（order-preserving dictionary encoding）没有必要。
    - [ ] 对于频繁更新的工作负载，字典编码的性能优于增量编码。
    - [ ] 以上都不是。

---
