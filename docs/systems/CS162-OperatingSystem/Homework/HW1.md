---
title: "HW 1 · List（侵入式链表与多线程词频）"
---

# HW 1: List

!!! info "原文与说明"
    本文是 [CS 162 HW 1: List](https://cs162.org/static/hw/hw-list/) 的中文翻译。
    原文由 List 主页与 lwords / pthread / pwords / Submission 共 5 个页面组成，此处按官方侧边栏顺序合并为一篇，逐页对应，未删减小节、清单、代码块与问题。
    代码、命令、函数与文件名保持原样；原文中的站内相对链接（如有）已补全为 `https://cs162.org/...` 下的绝对地址。如与英文原文有出入，以英文原文为准。
    原文版权归 CS 162 staff 所有。

!!! abstract "这个作业要做什么"
    - 站在**用户程序**的视角熟悉线程（thread）与进程（process），为之后在 Pintos 内核里支持这些概念打基础。
    - 读懂 `list.h` 的 Pintos 链表 API（侵入式链表），并用它实现 `word_count_l.c`，得到行为与 HW 0 中 `words` 的词频模式一致的 `lwords`。
    - 自己写驱动程序 `pwords.c`，配合 `word_count_p.c` 实现**每文件一线程**、**细粒度同步**的多线程词频统计 `pwords`。
    - 反复运行并分析 `pthread.c`，回答 5 个关于输出、栈、全局变量与线程创建的问题。
    - 在 Gutenberg 数据集上比较 `lwords` 与 `pwords` 的性能，回答 Gradescope 上的两个问题。

!!! warning "开始前请记住"
    - **不得修改** `list.h` 与 `list.c`；`word_count.h` 里已经给出的 `word_count_t`、`word_count_list_t` **必须**使用。
    - `lwords` 部分**必须使用 Pintos list API**，不能换成自己写的传统链表。
    - `pwords` **不允许物化中间结果**（即不能把每个线程的结果先写到单独文件再汇总）。
    - 同步必须**细粒度**：不得在 `pwords.c` 里用一把全局锁把 `count_words` 调用包起来，否则官方保留扣分的权利。
    - 提交前用 `make clean` 清掉二进制，**不要**把任何二进制 commit / push 上去；代码里也不要留多余的、调试用的打印语句。
    - 代码推送到仓库即触发自动评分器（autograder）；书面答案提交到 Gradescope。

<!-- 原文页面：./ -->
## 概述（Introduction）

在本作业中，你将从用户程序的角度熟悉线程与进程，这有助于你理解操作系统要如何支持这些概念。

在此过程中，你还会在**运行于 Linux 的用户程序**这一语境下，积累使用 Pintos 链表数据结构的经验。我们希望完成本作业能为你开始 Project Userprog 做好准备——在那个项目里，你要直接面对这些构造在 Pintos 内核中的实现。特别是，我们希望在你还不需要动 Pintos 之前，先让你在一个受控环境（bug 相对容易抓出来）里积累“如何把它们同时用于开发与测试”的经验。

### 开始（Getting started）

首先登录你的开发环境，获取起始代码。

```
cd ~/code/personal/
git pull staff main
cd hw-list 
```

要构建代码，运行 `make`，它应当生成四个二进制：`pthread`、`words`、`pwords` 与 `lwords`。提交给自动评分器时，注意不要 commit 并 push 任何二进制。你可以用 `make clean` 清掉不需要的二进制。

!!! note "注意"
    在本作业中运行可执行文件时，你**不需要**加 `-f` 参数。

### 骨架代码（Skeleton）

你会注意到，有些文件只提供了目标文件（object file）而没有源码。会编程的一部分含义就是能够在给定的抽象之上工作，所以我们省略了那些你完成本作业并不需要看的实现。

- **`list.h`** 提供 Pintos 链表抽象，直接取自 Pintos 源码。**`list.c`** 提供实现，但你应当能够只依据 `list.h` 中给出的 API 来使用这个库。**你不得修改这些文件。**
- **`word_count.h`** 定义你要实现的 API。我们已经提供了必要的数据结构 `word_count_t` 与 `word_count_list_t`，**你必须使用它们**。
- **`words.o`** 与 **`word_count.o`** 提供了运行 Homework Intro 中 `words` 程序所需方法的编译实现。你可以用这些程序的输出，作为你即将构建的其他程序应当输出什么的合理性检查（sanity check）。
- **`word_count_l.c`** 将容纳你基于 Pintos 链表对 `word_count.h` 中 API 的实现。编译时 `Makefile` 会提供 `PINTOS_LIST` 的宏定义。当 `word_count_l.c` 与 `lwords.o` 中的驱动链接并编译后，应当得到一个应用 `lwords`，其行为与 `words` 的词频模式完全一致，只是内部使用 Pintos 链表，而不是 Homework Intro 中那种传统链表。
- 类似地，**`word_count_p.c`** 将容纳你基于 Pintos 链表、并为多线程程序对词频数据结构做正确同步之后，对 `word count.h` 中 API 的实现。与 `lwords` 不同，你还需要在 `pwords.c` 中写驱动程序。当 `word_count_p.c` 与 `pwords.c` 放在一起编译后，应当生成一个应用 `pwords`，其行为与 `lwords` 以及 `words` 的词频模式一致，但内部使用多个线程。
- **`word_helpers.h`** 提供解析与统计单词的 API。**`word_helpers.o`** 提供这些方法的编译实现。
- **`pthread.c`** 实现了一个示例应用：它创建多个线程，并打印出某些内存地址与值。你可能会发现，把自己的 `pwords.c` 实现建立在 `pthread.c` 的基础上会很有帮助。虽然你不会在 `pthread.c` 里写任何代码，但你会阅读并分析它。

<!-- 原文页面：docs/lwords/ -->
## lwords

首先，阅读 `list.h` 以理解其 API。重点看文件开头那段大 docstring 里给出的示例。

接下来，通读 `word_count.h` 中的数据结构与方法。尤其注意 `word_count_t` 与 `word_count_list_t` 这两个结构体。你可能会发现，看看 `Makefile` 里用了哪些编译器标志（compiler flag）、以及它们如何影响结构体定义，会很有裨益。

最后，完成 `word_count_l.c`，正确实现 `word_count.h` 中给出的词频统计 API。**你必须使用 Pintos list API**。完成这处修改后，`lwords` 应当能正常工作（即表现出与 `words` 词频模式相同的行为）。

`wordcount_sort` 函数会按照作为参数传入的比较函数（comparator）对词频链表排序。虽然 `lwords` 用 `word_helpers.h` 中的 `less_count` 函数作为 `less` 参数，但 `wordcount_sort` 函数应当足够通用，能够接受任何合法的比较函数作为 `less` 参数。例如，把 `word_helpers.h` 中的 `less_word` 函数作为 `less` 参数传入，也应当能正常工作。

!!! tip "关于函数指针"
    如果你在理解和书写相关语法时有困难，可以看看[函数指针基础（basics of function pointers in C）](https://denniskubes.com/2013/03/22/basics-of-function-pointers-in-c/)。

!!! note "译者注"
    原文在本页只要求“通读 `word_count.h` 中的数据结构与方法”，并点名了 `word_count_t` 与 `word_count_list_t` 两个结构体，但**没有**把该头文件的内容印在页面上。因此本译文无法逐条列出其函数签名；实现时请以起始代码里的 `word_count.h` 为准，逐条对照每个函数 docstring 中写明的返回值与错误处理约定。

    另外，原文“……passing the `less word` function from `word_helpers.h` as the `less` parameter should.”一句在 `should` 之后似乎漏了动词，译文按语义补为“也应当能正常工作”。

<!-- 原文页面：docs/pthread/ -->
## pthread

仔细阅读 `pthread.c`。然后运行 `make`，并多次运行 `pthread`，观察它的输出。根据你的观察回答下列问题。

!!! question "关于 pthread.c 的问题"
    1. 程序每次运行的输出都一样吗？为什么一样或为什么不一样？

    2. 根据程序的输出，多个线程是否共享同一个栈（stack）？

    3. 根据程序的输出，多个线程是否共享同一批全局变量（global variable）？

    4. 根据程序的输出，`void *threadid` 的值是什么？这与该变量的类型 `(void *)` 有什么关系？

    5. 用第一个命令行参数，在 `pthread` 中创建大量线程。程序退出之前，所有线程都运行了吗？为什么运行了或为什么没有运行？*注意：请精确作答。含糊的回答不会给分。*

<!-- 原文页面：docs/pwords/ -->
## pwords

### 实现（Implementation）

`words` 与 `lwords` 都在单线程中运行，一个接一个地打开、读取并处理每个文件。在 `pwords` 中，你的任务是在使用多个线程的前提下提供同样的端到端功能。这意味着你**不允许物化中间结果**（即把每个线程的结果写到单独文件再汇总）。务必通读 `word_count.h` 与 `Makefile`，看看 `pwords` 用到了哪些宏。特别是，`word_count_list_t` 会与 `lwords` 中的不同。

`pwords.c` 将充当驱动程序，也就是说，它负责管理你所创建线程的创建与维护。每个文件应当在一个单独的线程中处理。我们建议你参考 `pthread.c`，从中获取组织代码的灵感与线索。

### 同步（Synchronization）

实现 `words_count_p.c` 时请记住，所有这些方法的功能与你之前在 `words_count_l.c` 中所做的完全相同。不过，你必须使用同步技术来确保不同线程之间的协调，以避免竞态条件（race condition）。

!!! warning "同步必须是细粒度的"
    **你的同步必须是细粒度的（fine-grained）。** 不同线程应当能够并发地打开并读取各自负责的文件，只把对共享数据的修改串行化。特别是，在 `pwords.c` 中用一个全局锁把对 `count_words` 函数的调用包起来是不可接受的，因为这会阻止多个线程并发读文件。我们保留对此类实现扣分的权利。相反，你应当只在 `word_count_p.c` 中同步对词频链表数据结构的访问。你还需要确保在打印结果或终止进程之前，所有这些修改都已完成。

我们建议你先只实现“每文件一线程”这部分（即不做同步）。这会与你写在 `word_count_l.c` 中的代码相当相似。你的程序甚至可能根本不报错，因为带同步 bug 的多线程程序在很多情况下*看起来*能正常工作。等你对各方法的逻辑有信心之后，再加入必要的同步。

为帮你找出程序里细微的同步 bug，我们在 `gutenberg/` 目录中为你的 `words` 程序提供了一个规模尚可的输入。这些文件取自 [Project Gutenberg](https://www.gutenberg.org/ebooks/search/?sort_order=downloads) 中精选的故事，挑选时特意选短篇，以免词频统计程序跑太久。务必把运行 `pwords` 的结果与运行 `words` 的结果作比较，以检查你的输出是否正确。如前所述，这并不能保证你的同步是正确的，但它可能提醒你注意那些在小输入上不会显现的细微同步 bug。

!!! note "译者注"
    原文此处把文件名写作 `words_count_p.c` 与 `words_count_l.c`，但本作业其余各处（以及 `Makefile`）用的是 `word_count_p.c` 与 `word_count_l.c`，译文保留原文写法以便对照。

### Gradescope 问题（Gradescope questions）

在正确实现 `pwords`（即通过自动评分器测试）之后，通过回答下列问题来比较 `lwords` 与 `pwords`。

!!! question "Gradescope 问题"
    1. 简要比较在 Gutenberg 数据集上运行时 `lwords` 与 `pwords` 的性能。你如何解释它们之间的性能差异？只需记录并解释你观察到的现象，无论结果是否符合你的预期！*提示：研究一下 `man time`。*

    2. 在什么情况下 `pwords` 会比 `lwords` 表现更好？在什么情况下 `lwords` 会比 `pwords` 表现更好？有没有可能以某种方式使用多线程，使其性能总是优于 `lwords`？

<!-- 原文页面：docs/submission/ -->
## 提交（Submission）

要提交并推送到自动评分器，请把你的改动推送到你的仓库。自动评分器应当会自动运行。几分钟之内，你应当收到一封来自自动评分器的邮件。如果你在半小时内没有收到自动评分器的邮件，请通过 Ed 上的私密帖通知 staff。

!!! warning "不要留下调试输出"
    你的代码中不应包含多余的或调试用的打印语句，因为这会干扰自动评分器。

你的书面回答应当提交到 Gradescope。

## 原文页面索引

1. [HW 1: List](https://cs162.org/static/hw/hw-list/) — 主页（Introduction / Getting started / Skeleton）
2. [lwords](https://cs162.org/static/hw/hw-list/docs/lwords/) — 用 Pintos list 实现 `word_count_l.c`
3. [pthread](https://cs162.org/static/hw/hw-list/docs/pthread/) — 阅读与分析 `pthread.c`，回答 5 个问题
4. [pwords](https://cs162.org/static/hw/hw-list/docs/pwords/) — 多线程实现、细粒度同步、Gradescope 问题
5. [Submission](https://cs162.org/static/hw/hw-list/docs/submission/) — 提交要求
