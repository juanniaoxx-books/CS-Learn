---
title: "HW 5 · MapReduce（容错作业调度）"
---

# HW 5: Map Reduce

!!! info "原文与说明"
    本文是 [CS 162 HW 5: Map Reduce](https://cs162.org/static/hw/hw-map-reduce/) 的中文翻译。
    原文由作业主页与 Background（RPC / MapReduce cluster / Code / Development / General tips）、
    Example MapReduce job、Job submission、Tasks、Fault tolerance、Conclusion 等页面组成，此处按官方侧边栏顺序合并为一篇，逐页对应，
    未增删技术内容。
    代码、命令、RPC 定义、`mr-client` 选项、测试名与文件名保持原样；站内相对链接已补全为 cs162.org 绝对地址。
    每个源页面的原始地址见文末「原文页面索引」。原文版权归 CS 162 staff 所有。

!!! note "译者注：关于链接与页面标记"
    原文中的站内链接写作 `/static/hw/...`（站点绝对路径）或 `../lab-rpc` 这类相对路径，照抄到本仓库都会失效。
    译文统一改写为以 `https://cs162.org` 为前缀的绝对地址，路径部分与原文逐字对应，未新增任何原文没有的链接。
    同页内的交叉引用（例如「见 `wc`」「见 `map-parallel`」）保留为本文档内的锚点链接。

!!! abstract "这个作业要做什么"
    - 用 C 实现一个**容错的 MapReduce 系统**：一个**协调者（coordinator）** 进程把任务分发给若干**工作者（worker）** 进程，由工作者执行真正的计算。
    - 实现四个 RPC：`SUBMIT_JOB`（提交作业）、`POLL_JOB`（轮询作业状态）、`GET_TASK`（工作者领取任务）、`FINISH_TASK`（工作者汇报任务完成/失败）。
    - 实现**先来先服务（first-come-first-served）** 的作业队列，并保证有可用任务时工作者不闲着（map 任务全部完成后才分配 reduce 任务）。
    - 实现**容错**：若某个未完成的任务自被分配起超过 `TASK_TIMEOUT_SECS` 秒仍未完成，就认为执行它的工作者已死，把该任务重新分配给其他工作者；map / reduce 函数报错等不可修复的错误则让整个作业失败。
    - 作业分三段计分：RPC Lab（占 5%）、Checkpoint（占 5%）、Final（其余全部任务）。

!!! warning "开始前请记住"
    - 动手前必须先完成 [RPC Lab](https://cs162.org/static/hw/lab-rpc/)（`rpcgen` 的引导式入门）。Lab 占本作业总分的 5%，代码放在**单独的** `lab-rpc` 目录里；只有 push `lab-rpc` 目录下的代码才会触发 Lab 部分的自动评分器。
    - **Lab 部分与 Checkpoint 部分都没有延期（no extensions）**，但你可以随意使用 slip days。
    - Checkpoint 覆盖到 [Tasks](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 一节（含该节）为止，占 5%；**Checkpoint 的自动评分器构建需要你手动触发**。
    - 若错过 Checkpoint，只要在最终截止时间前通过全部测试（且假定 Lab 按时完成），本作业最高可得 95%；若 Lab 也没按时交，最高 90%。
    - 本作业不严格要求内存管理：**不会**检查你是否 `free` 了所有分配的数据；但导致段错误等严重问题的糟糕内存管理仍会让你挂测试，不必为不影响功能的内存泄漏耗费大量时间。
    - 题面统一用「协调者（coordinator）」而不是「master」这一术语。

## 概述（Introduction）

<!-- 原文页面：./ -->

[MapReduce](https://static.googleusercontent.com/media/research.google.com/en//archive/mapreduce-osdi04.pdf) 是一种用于可扩展（scalable）、高度并行（highly parallelized）数据处理的编程模型。它把开发容错分布式系统的复杂性抽象掉，只暴露一个简单的 API，由用户指定两个函数：

- *map*：从输入数据中产生一组键值对（key/value pair）

- *reduce*：把同一个键对应的各个值合并起来

借助这两个函数，任务可以被自动并行化，并在一个集群（cluster）上执行。这一范式尤其强大，因为它让几乎没有分布式系统背景的程序员，也能为各种各样的现实任务写出可并行的代码。

本作业大致基于 [MIT 的一个 lab](https://pdos.csail.mit.edu/6.824/labs/lab-mr.html)，你将用 C 实现自己的容错 MapReduce 系统。具体来说，你要实现一个**协调者（coordinator）** 进程，它把任务分发给执行实际计算的**工作者（worker）** 进程。你还要通过实现任务重分配来处理工作者失败。你要构建的系统设计，与 [MapReduce 论文](https://static.googleusercontent.com/media/research.google.com/en//archive/mapreduce-osdi04.pdf) 中描述的相似。

本作业中我们使用「协调者（coordinator）」这一术语，而不是「master」。

!!! note "关于内存管理"
    本作业的目的是教你分布式算法，因此我们不会对内存管理过于严格（即不会测试你是否 `free` 了所有分配的数据）。
    当然，导致段错误（segmentation fault）或其他严重问题的糟糕内存管理会让你通不过测试，但不必花大量时间去担心那些不影响代码功能的内存泄漏。

---

### 组成部分（Components）

本作业被拆成三个部分，各有不同的截止时间，以帮助你分散工作量。截止时间可在 Ed 上查到。

#### RPC lab

为了帮你建立「协调者如何与工作者通信」的基本概念，我们准备了一个 [lab](https://cs162.org/static/hw/lab-rpc/)，带你走一遍 `rpcgen` 的工作方式。`rpcgen` 是一个协议编译器，能帮助你用 C 编写远程过程调用（Remote Procedure Call, RPC）应用。这个 Lab 占本作业总分的 5%。Lab 的代码放在一个与 HW Map Reduce 其余代码（`hw-map-reduce`）分开的独立目录（`lab-rpc`）里。要触发 Lab 部分的自动评分器，你必须 push `lab-rpc` 目录下的代码。**本作业的 Lab 部分没有延期。不过，你可以随意使用任意多的 slip days。**

#### Checkpoint

你需要在更早的截止时间之前完成本作业的第一部分（到 [Tasks](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 一节，含该节）。这个检查点占本作业总分的 5%。**注意：Checkpoint 的自动评分器构建需要你手动触发。** 如果你错过了检查点，只要在最终截止时间前通过全部测试（并假定你按时完成了 Lab），本作业最高可得 95%；如果你连 Lab 也没按时交，最高可得 90%。**本作业的 Checkpoint 部分没有延期。不过，你可以随意使用任意多的 slip days。**

#### Final

最后一部分由其余任务组成（一直到 [Fault tolerance](https://cs162.org/static/hw/hw-map-reduce/docs/fault-tolerance/)）。

---

### 开始（Getting started）

要开始，请登录你的开发环境并获取起始代码（starter code）。

```
cd ~/code/personal
git pull staff main
cd hw-map-reduce
```

如果你在其他（虚拟）机器上改过自己的仓库，请确保也运行 `git pull personal main`。

---

## 背景（Background）

<!-- 原文页面：docs/background/ -->

!!! note "译者注"
    该页在官网上只是一份目录（Table of contents）。按翻译规范，目录通常可以删去，但这一页的全部内容就是目录，因此下面保留其条目（链接已补成绝对地址）；
    这 5 节在本文中接着依次展开。

- [RPC](https://cs162.org/static/hw/hw-map-reduce/docs/background/rpc/)

- [MapReduce cluster](https://cs162.org/static/hw/hw-map-reduce/docs/background/map-reduce/)

- [Code](https://cs162.org/static/hw/hw-map-reduce/docs/background/code/)

- [Development](https://cs162.org/static/hw/hw-map-reduce/docs/background/development/)

- [General tips](https://cs162.org/static/hw/hw-map-reduce/docs/background/general_tips/)

## RPC

<!-- 原文页面：docs/background/rpc/ -->

在开始本作业之前，请确保你已完成 [RPC Lab](https://cs162.org/static/hw/lab-rpc/)，它提供了在 C 中实现 RPC 应用的引导式入门。

---

## MapReduce 集群（MapReduce cluster）

<!-- 原文页面：docs/background/map-reduce/ -->

本节将介绍该系统预期如何工作的一些重要高层概念。在深入规格说明的其余部分之前，先熟悉下面的术语会很有用。

### 工作流程（Workflow）

我们的 MapReduce 集群由一个**协调者（coordinator）** 和若干**工作者（worker）** 组成。集群可以运行多个不同的**应用（application）**，每个应用由一个 `map` 函数和一个 `reduce` 函数定义。

在 MapReduce 集群上运行一个作业（job）的一般流程如下：

1. 客户端（client）发起 `SUBMIT_JOB` 提交作业，其中包含：

   - **输入文件（Input files）**：包含待处理数据的文件

   - **输出目录（Output directory）**：写入最终输出的目录

   - **期望运行的应用（Desired application）**：在给定输入文件上运行的应用（例如词频统计）

   - **reduce 任务的数量（Number of reduce tasks）**：把 map 出来的键划分成多少个集合

2. 随后协调者会把 **map 任务**分配给各个工作者。一个 map 任务就是在单个输入文件所含的数据上运行应用的 `map` 函数。这些 map 任务的结果**存储在磁盘上的临时文件**中，可以被其他工作者读取；不过在实践中工作者各自有独立的磁盘，因此需要时会通过网络向其他工作者请求数据。每个输入文件应当对应一个 map 任务，因此 map 任务的数量等于输入文件的数量。每个 map 任务由一个唯一的 **map 任务编号（map task number）** 标识。

3. 当所有 map 任务完成后，协调者会给每个工作者分配一个 **reduce 任务**（即一组需要调用应用 `reduce` 函数的键）。为了取回其他工作者上 map 任务的结果，执行 reduce 任务的工作者必须发送 RPC 请求所需的数据。每个 reduce 任务由一个唯一的 **reduce 任务编号（reduce task number）** 标识。

4. 最后，执行 reduce 的工作者把结果写入磁盘；之后客户端就可以对输出目录中的 MapReduce 输出文件做它所需的任何后续处理（postprocessing）。

### 容错（Fault tolerance）

MapReduce 集群还应当**容错（fault tolerant）**。这意味着它能容忍工作者崩溃与失败，并按需把任务重新分配给仍然存活的工作者。

---

## 代码（Code）

<!-- 原文页面：docs/background/code/ -->

!!! tip "代码看起来很多，但大半已经写好了"
    这段代码看起来可能很多，但其中大部分已经为你写好。完成本作业你只需要理解并修改大约 3 个文件。

```
.
├── Makefile
├── app
│   ├── app.c
│   ├── app.h
│   ├── grep
│   │   ├── grep.c
│   │   └── grep.h
│   ├── vertex_degree
│   │   ├── vertex_degree.c
│   │   └── vertex_degree.h
│   └── wc
│       ├── wc.c
│       └── wc.h
├── bin
├── client
│   ├── client.c
│   └── client.h
├── codec
│   ├── codec.c
│   └── codec.h
├── coordinator
│   ├── coordinator.c
│   ├── coordinator.h
│   ├── job.c
│   └── job.h
├── data
│   ├── alphabet2
│   │   ├── letters1.txt
│   │   └── letters2.txt
│   ├── graph-edges-medium
│   │   ├── 00.txt
│   │   ├── 01.txt
│   │   ├── 02.txt
│   │   ├── 03.txt
│   │   └── 04.txt
│   └── gutenberg
│       ├── p.txt
│       ├── q.txt
│       ├── r.txt
│       ├── s.txt
│       ├── t.txt
│       └── u.txt
├── lib
│   ├── lib.c
│   └── lib.h
├── rpc
│   └── rpc.x
└── worker
    ├── worker.c
    └── worker.h
```

**`app/`**

MapReduce 应用，例如词频统计（word count）与分布式 grep。你不能修改该文件夹中任何已有文件，不过如果你愿意，可以自由测试自己写的 MapReduce 应用。

**`bin/`**

由 `make` 生成的可执行文件。

**`client/`**

MapReduce 客户端的代码。你不能修改这些文件。

**`codec/`**

序列化（serialization）的辅助函数，工作者实现用它们在读写数据。你不能修改该文件夹中的代码，因为我们的测试依赖它。

**`coordinator/`**

MapReduce 协调者的代码。你的所有改动都应当在这个文件夹里完成。你的大部分改动很可能落在 `coordinator.c` 文件中，不过你也可以把一些与具体作业相关的逻辑封装在 `job.c` 与 `job.h` 里。用于保存协调者状态的结构体定义可以在 `coordinator.h` 中找到。

**`data/`**

用于测试你的 MapReduce 实现的数据文件。`alphabet2` 与 `gutenberg` 文件夹中的数据可用于 `wc`（词频统计）和 `grep` 应用，而 `graph-edges-medium` 文件夹中的数据用于 `vertex-degree` 应用。

**`lib/`**

可能对你的实现有用的辅助函数、类型与常量。你不能修改这个文件，但鼓励你翻一翻它的内容。

**`rpc/`**

协调者服务端的协议定义与自动生成的代码。定义文件 `rpc.x` 包含你需要实现的 RPC，以及它们的参数与返回类型。你可以查看自动生成的 `rpc.h`，了解 XDR 定义语言是如何被翻译成 C 的。

**`worker/`**

MapReduce 工作者的代码。你不能修改这些文件，不过在高层次上通读一遍工作者的行为可能会有帮助。

---

## 开发（Development）

<!-- 原文页面：docs/background/development/ -->

骨架代码（skeleton code）实现了一个基础客户端，可以把作业提交给协调者；它还包含协调者与工作者互相通信所需的完整 RPC 应用定义。工作者进程的完整实现也已一并提供。你要实现的是协调者：把任务分配给工作者，并以容错的方式完成已提交的作业。

!!! note "不需要同步"
    请记住，本作业使用的 RPC 服务器不是多线程的，因此你不需要考虑同步。

### 用法（Usage）

运行 `make` 会在 `bin/` 文件夹里生成 3 个可执行文件：`mr-coordinator`、`mr-worker` 和 `mr-client`。启动你自己的 MapReduce 集群并向其提交作业的预期流程如下（命令在作业的根目录下运行）：

!!! warning "现在还不会有任何输出"
    在你开始实现自己的 MapReduce 系统之前，这个过程不会产生任何输出。

1.  通过执行 `sudo service rpcbind start`，让 Docker 容器能够运行 `rpcbind` 调用。你不需要运行这条命令多次；不过，每次重启你的 Docker 工作区之后都必须重新执行一次。

2.  不带参数运行 `mr-coordinator` 可执行文件来启动协调者。具体来说，可以运行：

    ```
    ./bin/mr-coordinator
    ```

3.  在多个终端窗口中（或在同一终端的后台多次）不带参数运行 `mr-worker` 可执行文件，启动一个或多个工作者。它们随后会连接到协调者的 RPC 服务器请求任务，并且一旦协调者被杀掉，它们也会随之退出。

    我们强烈建议使用 [`tmux`](https://github.com/tmux/tmux/wiki)。下面给出了运行单个工作者（应在多个终端中运行）和多个工作者（在一个终端的后台运行）的命令：

    ```
    ./bin/mr-worker                                 # 多个终端
    for i in {1..5}; do (./bin/mr-worker &); done   # 单个终端（5 个工作者）
    ```

4.  运行 `mr-client submit` 提交一个或多个作业。参数解析这一步已经为你实现好了。用法细节如下。

    ```
    Usage: mr-client submit [OPTION...] [FILES]...
    Submit a job to a MapReduce cluster

      -a, --app=APP                     The name of the MapReduce application
      -n, --num-reduce=NUM_REDUCE       The number of reduce tasks [default: 5]
      -o, --output-dir=OUTPUT_DIR       The directory in which output files should be stored
      -w, --wait                        Whether or not to wait until the job is finished
      -x, --args=ARGS                   Arguments to the supplied MapReduce application
      -?, --help                        Give this help list
          --usage                       Give a short usage message
    ```

    可用的选项有：

    **`--app`**

    > 选择在给定的输入文件上运行哪个应用。例如 `--app wc` 会运行词频统计应用。

    **`--num-reduce`**

    > 要把键值对划分进多少个 reduce 任务。

    **`--output-dir`**

    > 写入 MapReduce 输出文件的目录。**注意不要用同一个输出目录提交多个作业，因为读取中间文件时会导致竞态条件（race condition）。**

    **`--args`**

    > 提供给所指定 MapReduce 应用的辅助参数（对 grep 应用来说就是被搜索的那个词）。

    例如，要在整个 `gutenberg` 数据集上提交一个词频统计作业并等它完成，你可以在作业的根目录下运行：

    ```
    ./bin/mr-client submit -a wc -o out -w -n 10 data/gutenberg/*
    ```

5.  作业完成后，通过调用 `mr-client process` 对最终输出做后续处理。用法细节如下。

    ```
    Usage: mr-client process [OPTION...]
    Post-process the output of a completed MapReduce job.

      -a, --app=APP                     The name of the MapReduce application
      -n, --num-reduce=NUM_REDUCE       The number of reduce tasks [default: 5]
      -o, --output-dir=OUTPUT_DIR       The directory in which output files should be stored
      -?, --help                        Give this help list
          --usage                       Give a short usage message
    ```

    这些选项与上面相同。不过请注意，这里不需要指定输入文件。

    要处理上一步提交的那个示例作业，你可以在作业的根目录下运行：

    ```
    ./bin/mr-client process -a wc -o out -n 10
    ```

要检查你的词频统计输出是否正确，你可以把 `mr-client process` 的输出与提供的 `words` 可执行文件的输出作比较，后者可以用 `./words [FILES]...` 运行。类似地，你可以用 `grep` 命令验证你的 grep 输出（例如 `grep test data/gutenberg/*` 会在 `gutenberg` 数据集中搜索包含 `test` 的行）。

### 测试与调试（Testing and debugging）

我们一般建议插入 `printf` 语句，用来对自己的代码做基本正确性检查（sanity check）。**务必让你的 `printf` 语句以换行符结尾，这样它们才会立即刷新到控制台。** 如果你把代码写得模块化，还可以自己写单元测试，验证你实现的数据结构行为是否正确。

关于 MIT [6.824](https://pdos.csail.mit.edu/6.824/) 的 TA 给出的更通用的调试技巧，见 [这里](https://pdos.csail.mit.edu/6.824/notes/debugging.pdf) 与 [这里](https://blog.josejg.com/debugging-pretty/)。

!!! tip "如何调试容错部分"
    调试本作业的容错部分时，我们建议在工作开始执行 map 任务之前插入 `printf` 与 `sleep` 语句。这样你就可以在某个工作者完成任务之前按 `Ctrl-C` 手动让它崩溃，并验证协调者是否把相应的任务重新分配给了其他工作者。具体来说，你要在起始代码 `worker/worker.c` 第 23 行 `worker` 调用 `get_task_1` 之后紧接着加一条 `sleep` 语句，这样工作者就会在收到任务之后、执行该任务之前崩溃。

另外，在本地复现失败的测试时，也请务必尝试不同的集群规模（即不同数量的工作者）和不同的参数（例如 `n_map` 与 `n_reduce`）。许多测试会在改变所有这些参数的情况下测试你的代码，而某些错误在默认设置下可能根本不会出现。

#### 详细测试拆解（Detailed testing breakdown）

尽管自动评分器会提供关于每个测试检查了什么的基本信息，但有时很难判断该从哪里开始调试。下面给出每个测试的一些额外细节，以及可能导致它们失败的常见问题提示。

!!! tip "尽量晚一点再翻这一节"
    我们建议你尽量少参考本节，因为自己思考实现中可能存在的问题会让你学到更多。不过我们也理解，调试那些难以在本地复现、又看不出所以然的测试有时确实令人沮丧。在 Ed 或 OH（答疑时间）上就自动评分器测试提问之前，请先看下面的提示。

各测试（按测试套件中的顺序）：

- [`poll-bad-id`](#poll-bad-id)

- [`wc`](#wc)

- [`grep`](#grep)

- [`vertex-degree`](#vertex-degree)

- [`map-parallel`](#map-parallel)

- [`map-parallel-add-worker`](#map-parallel-add-worker)

- [`reduce-parallel`](#reduce-parallel)

- [`reduce-parallel-add-worker`](#reduce-parallel-add-worker)

- [`mr-concurrent`](#mr-concurrent)

- [`coordinator-no-work`](#coordinator-no-work)

- [`mr-queue-order`](#mr-queue-order)

- [`queue-map-multiple`](#queue-map-multiple)

- [`mr-no-duplicates`](#mr-no-duplicates)

- [`map-crash`](#map-crash)

- [`reduce-crash`](#reduce-crash)

- [`rand-crash`](#rand-crash)

- [`crash-multi-job`](#crash-multi-job)

- [`crash-no-duplicates`](#crash-no-duplicates)

- [`submit-bad-app`](#submit-bad-app)

- [`map-error`](#map-error)

- [`reduce-error`](#reduce-error)

##### `poll-bad-id`

检查对非法作业 ID 的轮询（poll）会返回错误，且不会让协调者崩溃。该测试还会提交合法作业，并确保即使与非法 `POLL_JOB` 请求交错，这些合法作业的输出仍然正确。

!!! tip "潜在 bug"
    - 在访问作业的字段之前没有检查该作业是否存在（错误表现：段错误，以及尝试联系已崩溃的协调者时出现 RPC 问题）。
    - 作业 ID 分配错误（错误表现：本应非法的 ID 变成了合法 ID）。
    - 当提供的 ID 非法时，`POLL_JOB` RPC 没有返回 `invalid_job_id = true`（错误表现：非法 ID 没有导致错误；若把 `done` 置为 `false`，则表现为超时）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `wc`

运行词频统计应用。该测试会用不同类型的输入提交作业（文件大小偏小或偏大、输入文件数量少或多、`n_reduce` 偏低或偏高等），因此如果你用默认参数无法复现失败，可能需要修改这些参数。

!!! tip "潜在 bug"
    - 内存访问／内存管理不当（错误表现：段错误，以及尝试联系已崩溃的协调者时出现 RPC 问题）。
    - 作业提交相关的实现错误：
        - 作业完成时 `POLL_JOB` RPC 没有返回 `done = true`（错误表现：超时）。
        - 作业尚未完成时 `POLL_JOB` RPC 就返回 `done = true`（错误表现：输出不正确）。
    - 任务相关的实现错误：
        - 任务分配错误：
            - 把同一个任务分配多次（错误表现：输出不正确）。
            - 忘记分配某个任务（错误表现：超时或输出不正确）。
            - 在所有 map 任务完成之前就分配 reduce 任务（错误表现：打开中间文件出错；工作者在读取文件的同时文件被写入，导致工作者段错误）。
        - 已完成任务的处理错误：
            - 所有任务都完成时没有把作业标记为完成（错误表现：超时）。
            - 在所有任务完成之前就把作业标记为完成（错误表现：超时）。

##### `grep`

运行 grep 应用。

!!! tip "潜在 bug"
    - 没有把 `args` 正确传到工作者（错误表现：输出不正确）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `vertex-degree`

运行 vertex degree 应用。

!!! tip "潜在 bug"
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `map-parallel`

检查 map 任务能否被并行执行。具体来说，该测试不允许任何 map 任务完成，直到所有 map 任务都被分配给一个工作者池，而这个池的大小等于可用 map 任务的数量。

!!! tip "潜在 bug"
    - 在分配新任务之前，等待已分配任务的 `FINISH_TASK` RPC（错误表现：超时）。
    - 把 map 任务分配多次（错误表现：超时）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `map-parallel-add-worker`

检查即使工作者在作业启动之后才加入集群，map 任务也能并行执行。由于这些 RPC 的性质，该测试实际上与 [`map-parallel`](#map-parallel) 相同。

!!! tip "潜在 bug"
    - 允许 reduce 任务在 map 任务完成之前运行（错误表现：在工作者数量不足以接收 map 任务的情况下作业就完成了）。
    - 见 [`map-parallel`](#map-parallel)。

##### `reduce-parallel`

检查 reduce 任务能否被并行执行。具体来说，该测试不允许任何 reduce 任务完成，直到所有 reduce 任务都被分配给一个工作者池，而这个池的大小等于可用 reduce 任务的数量。

!!! tip "潜在 bug"
    - 在分配新任务之前，等待已分配任务的 `FINISH_TASK` RPC（错误表现：超时）。
    - 把 reduce 任务分配多次（错误表现：超时）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `reduce-parallel-add-worker`

检查即使工作者在作业启动之后才加入集群，reduce 任务也能并行执行。由于这些 RPC 的性质，该测试实际上与 [`reduce-parallel`](#reduce-parallel) 相同。

!!! tip "潜在 bug"
    - 在所有 reduce 任务完成之前就把作业标记为完成（错误表现：在工作者数量不足以接收 reduce 任务的情况下作业就完成了）。
    - 见 [`reduce-parallel`](#reduce-parallel)。

##### `mr-concurrent`

并发运行多个 MapReduce 作业。该测试会提交若干作业，并确保它们全部完成、产生正确的输出。

!!! tip "潜在 bug"
    - 排队逻辑错误：在另一个作业正在运行期间提交的作业没有被登记（错误表现：超时，或非法作业 ID 错误）。
    - 多作业下的任务分配逻辑错误：
        - 作业 2 中某个任务完成时，把作业 1 中的某个任务标记为已完成（错误表现：超时或输出不正确）。
        - 作业在完成之前就被从队列中移除（错误表现：超时）。
        - 作业完成后没有从队列中移除，导致后面作业的任务得不到分配（错误表现：超时）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `coordinator-no-work`

检查协调者本身不执行 MapReduce 任务。

!!! tip "潜在 bug"
    - 直接从协调者调用工作者的函数，而不是通过 RPC 分配任务。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `mr-queue-order`

检查任务是否按正确的顺序分配给工作者。作业应当按提交顺序运行（即作业 1 的任务应当先于作业 2 的任务运行）。

!!! tip "潜在 bug"
    - 以随机顺序分配任务，或没有记录作业提交的顺序（错误表现：任务分配顺序不正确）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `queue-map-multiple`

检查多个作业的 map 任务能否并行运行。具体来说，这测试即使作业 1 的 map 任务仍在进行中，作业 2 的 map 任务也能被分配给空闲的工作者。

!!! tip "潜在 bug"
    - 等一个作业完成之后才运行后面作业的任务（错误表现：超时）。
    - 等前一个作业的 map 阶段完成之后才运行下一个作业的 map 阶段（错误表现：超时）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `mr-no-duplicates`

检查没有任务被分配超过一次。

!!! tip "潜在 bug"
    - 容错逻辑错误，在必要的超时到期之前就重新分配任务（错误表现：任务被分配多次）。
    - 只根据任务是否已完成来分配任务，而没有记录哪些任务已经被分配过（错误表现：任务被分配多次）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `map-crash`

检查即使某个工作者在 map 任务期间崩溃，MapReduce 作业也能完成。该测试会在若干不同的工作者池大小和不同的崩溃次数下运行。

!!! tip "潜在 bug"
    - 容错逻辑错误：
        - 在必要的超时到期之前就重新分配任务（错误表现：输出不正确）。
        - 在必要的超时到期之后仍没有重新分配失败的任务（错误表现：超时）。
        - 收不到 `FINISH_TASK` RPC 时就把作业标记为失败，而不是重新分配该任务（错误表现：作业失败）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `reduce-crash`

检查即使某个工作者在 reduce 任务期间崩溃，MapReduce 作业也能完成。该测试会在若干不同的工作者池大小和不同的崩溃次数下运行。

!!! tip "潜在 bug"
    - 容错逻辑错误（见 [`map-crash`](#map-crash)）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `rand-crash`

检查即使工作者随机崩溃，MapReduce 作业也能完成。

!!! tip "潜在 bug"
    - 容错逻辑错误（见 [`map-crash`](#map-crash)）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `crash-multi-job`

检查即使多个作业的任务都未能完成，MapReduce 作业也能完成。

!!! tip "潜在 bug"
    - 容错逻辑只对单个作业有效，因为只按任务 ID（而不是同时按任务 ID 与作业 ID）记录已分配的任务（错误表现：超时）。
    - 容错逻辑错误（见 [`map-crash`](#map-crash)）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `crash-no-duplicates`

检查一个或多个工作者崩溃时不会调度出多余的任务。

!!! tip "潜在 bug"
    - 容错逻辑没有记录失败的任务是否已被重新分配（错误表现：任务被分配多次）。
    - 容错逻辑错误（见 [`map-crash`](#map-crash)）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `submit-bad-app`

检查提交带有非法 app 的作业会导致错误。

!!! tip "潜在 bug"
    - 即使提交的作业 app 非法，`SUBMIT_JOB` RPC 仍返回一个合法的作业 ID（即 `job_id >= 0`）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `map-error`

检查 MapReduce 集群能容忍 map 函数出错。

!!! tip "潜在 bug"
    - 忽略 `FINISH_TASK` RPC 中的 `success` 标志（错误表现：读取临时文件出错）。
    - 对 `success = false` 的任务仍尝试重新分配，尽管这些是永久性错误（错误表现：超时）。
    - 对已失败的作业调用 `POLL_JOB` 时没有返回 `done = true` 与 `failed = true`（错误表现：若 `done = false` 则超时；若 `failed = false` 则缺失错误）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

##### `reduce-error`

检查 MapReduce 集群能容忍 reduce 函数出错。

!!! tip "潜在 bug"
    - 忽略 `FINISH_TASK` RPC 中的 `success` 标志（错误表现：读取输出文件出错）。
    - `success` 标志处理错误（见 [`map_error`](#map-error)）。
    - [作业提交（Job submission）](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) 或 [任务（Tasks）](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 实现错误（见 [`wc`](#wc)）。

---

## 通用建议（General tips）

<!-- 原文页面：docs/background/general_tips/ -->

### 规划（Planning）

- **尽早开始。** 本作业需要的设计工作比之前的作业多得多；只要你留出一些时间仔细思考打算如何实现，它就会容易得多。

- **先把整篇规格说明读完。** 与之前的作业不同，本作业的各个子部分彼此紧密依赖。如果实现时没有把系统的整体行为考虑进去，之后再想把新功能「焊」上去会非常困难。

- **不要一上来就写代码。** 直接跳进代码很容易丢掉全局。哪怕只写一份极短的设计文档，也能在之后避免许多难以定位的 bug 上帮上大忙。

- **以简单为设计目标。** 我们不考查你能否做出最高效或最优雅的方案。在决定实现哪个设计时，选那个你确信能正确实现、并且确定满足必要约束的方案，哪怕它看起来并非最优。一个你能看懂的设计，比一个更优雅但你并未完全理解的设计更容易调试。

### 实现（Implementation）

- **把每个部分都充分测试。** 在进入下一部分之前，用日志语句检查所有相关状态，确认你实现的每一节都完全按你的意图工作。这会大大降低之后定位 bug 的难度：因为你可以在一定程度上确信，bug 不在那些你已经单独测过的部分里。

- **先用 print 语句，再调试你的逻辑。** 本作业中你要写的代码相对短，而且分散在几个可以单独检查的 RPC 中。我们建议先用 print 语句判断是哪个 RPC 的行为看起来不对，然后逐行检查该 RPC 的实现，确认代码行为与你的意图一致。仔细通读规格说明并与代码的预期行为作对比，也能帮你找出不少 bug。

### 寻求帮助（Getting help）

- **把你的想法讲给 TA 和其他同学听。** 虽然你不能与其他同学共享代码或实现层面的细节，但分享「如何实现期望行为」的高层想法是完全可以的。这能帮你确认自己对作业的理解没有偏差，也能看看有没有更好的解决思路。

- **问问别人什么做法有效、什么无效。** 如果你卡在一个难以发现的 bug 上，而重读 [详细测试拆解（Detailed testing breakdown）](https://cs162.org/static/hw/hw-map-reduce/docs/background/development/) 一节也没能解决问题，你可以在 Ed 或 OH 上问其他同学或 TA，他们遇到过的哪些错误会导致类似的 bug。请记住，你不能让其他同学为了调试而查看你的代码；但有些常见的逻辑错误别人很可能也踩过。

---

## 示例 MapReduce 作业（Example MapReduce job）

<!-- 原文页面：docs/example/ -->

本节描述一个示例，展示在本作业中你要实现的 MapReduce 集群上运行词频统计所涉及的各个步骤。这只是一个示例；不要把你在这里看到的任何数字硬编码（hardcode）。MapReduce 的实际运行方式可能因是否发生、以及何时发生故障而不同。

工作者轮询任务的顺序，以及它们完成任务所需的时间都是不确定的（non-deterministic）。具体哪个工作者拿到了哪个任务，对你的实现来说并不重要。

### 搭建（Setup）

!!! example "启动集群"
    1. 启动协调者（`mr-coordinator`）。

    2. 几秒钟后，启动 3 个工作者（`mr-worker`）。我们把这几个工作者称为 worker 1、worker 2 和 worker 3。

### 作业提交（Job submission）

!!! example "提交与轮询"
    1. 一个客户端（`mr-client`）通过 `SUBMIT_JOB` RPC 提交这个作业：

        ```
        files = [
          "data/gutenberg/p.txt",
          "data/gutenberg/q.txt",
          "data/gutenberg/r.txt",
          "data/gutenberg/s.txt"
        ]
        output_dir = "/tmp/hw-map-reduce/gutenberg"
        app = "wc"
        n_reduce = 2
        args = [1, 2, 3]
        ```

        *注意：词频统计的 map 与 reduce 函数并不使用 `args`，这里列出它们只是为了演示在可能依赖 `args` 的其他应用中该如何使用。*

        由于有 4 个输入文件，因此有 4 个 map 任务（每个输入文件一个）。由于 `n_reduce` 是 2，因此有两个 reduce 任务。

    2. 协调者接受该作业，给它分配 ID 0，并把该 ID 返回给客户端。作业被加入协调者的队列。

    3. 客户端用 `job_id = 0` 周期性地通过 `POLL_JOB` RPC 轮询作业状态，以了解它何时完成或失败。

### map 任务执行（Map task execution）

!!! example "三个工作者并行执行 map 任务"
    1. Worker 1 向协调者轮询任务，被分配到作业 0 的 map 任务 0。

    2. Worker 2 向协调者轮询任务，被分配到作业 0 的 map 任务 1。类似地，worker 3 被分配到作业 0 的 map 任务 2。

    3. 每个工作者执行分配给它的 map 任务。这部分已经为你实现好了，因此你不必完全理解它。如果你感兴趣，可以看看：

        - 它们会在磁盘上创建 `n_reduce` 个（这里是 2 个）名为 `mr-i-j` 的临时文件，其中 `i` 是 map 任务编号，`j` 是 reduce 任务编号。我们把这些中间输出文件称为**桶（bucket）**。

        - 它们把输入文件读入内存（例如 map 任务 0 会读取 `data/gutenberg/p.txt`）。

        - 它们调用 `wc` 应用对应的 map 函数。键是输入文件名，值是文件内容。辅助参数 `[1, 2, 3]` 也会传给 map 函数。

        - 它们遍历得到的键值对。对每个 KV 对：

            - 用 `lib/lib.h` 中的 `ihash` 函数对键做哈希。

            - 通过计算 `ihash(key) % n_reduce` 选定一个 reduce 桶。

            - 用 `codec/codec.c` 中实现的长度分隔写入器（length-delimited writer）把该 KV 对写入对应的桶。先写键，再写值。

    4. Worker 1、2、3 完成各自的 map 任务，并通知协调者。

    5. 协调者把最后一个 map 任务（任务 3）分配给 worker 1。由于没有可用的任务，worker 2 与 worker 3 只能空闲（map 任务必须先全部完成，reduce 任务才能被分配）。它们周期性地轮询协调者，看是否有新任务可用。

    6. Worker 1 完成它的 map 任务并通知协调者。此时所有 map 任务都已完成。

### reduce 任务执行（Reduce task execution）

!!! example "reduce 任务开始执行"
    1. Worker 1 与 worker 2 向协调者轮询，分别被分配到 reduce 任务 0 与 1。紧接着，worker 2 崩溃了。

    2. Worker 1 开始执行 reduce 任务 0。它从映射阶段产生的、属于 reduce 任务 0 的中间文件中读入相关的键值对。

    3. Worker 1 把自己拿到的所有键值对拼接起来，然后按键排序。同样，这段逻辑已经为你实现好了；不过为了更好理解它的工作方式，你可以看看 [Daniel 的笔记](https://cs162.org/static/readings/map_reduce_example.pdf) 或起始代码。

    4. 对每一组键相同的键值对：

        - 以键 `K`、`K` 对应的那些值组成的列表、以及辅助参数 `[1, 2, 3]` 调用词频统计的 reduce 函数。reduce 函数返回单个值 `V`。

        - 把 `(K, V)` 写入输出文件 `/tmp/hw-map-reduce/gutenberg/mr-out-0`。

    5. Worker 1 完成 reduce 任务 0 并通知协调者。

!!! example "worker 2 崩溃后的故障恢复"
    1. Worker 1 与 worker 3 持续向协调者轮询任务。过了一段时间仍没有收到 worker 2 完成任务的通知，协调者就会意识到 worker 2 已经崩溃。由于 worker 2 当时正在执行 reduce 任务 1，协调者会把 reduce 任务 1 排入重新执行。

    2. 下一次 worker 3 向协调者轮询时，它被告知去执行 reduce 任务 1。Worker 1 则继续等待。

    3. reduce 任务成功完成，协调者收到通知。协调者记下作业 0 的所有任务都已完成。

### 作业完成（Job completion）

!!! example "客户端取得最终结果"
    1. 在 MapReduce 客户端发起的下一次 `PollJob` RPC 中，协调者通知客户端该作业已完成。

    2. 客户端对 MapReduce 的输出文件做一些后续处理，把它们转换成人类可读的格式。我们的自动评分器会检查这份最终输出。

---

## 作业提交（Job submission）

<!-- 原文页面：docs/job-submission/ -->

在这一部分，你要实现让协调者处理来自客户端的 `SubmitJob` 与 `PollJob` RPC 的逻辑。

### 数据结构（Data structures）

先想想：为了跟踪每个 MapReduce 作业的状态，你需要哪些信息。

!!! question "先想清楚这几件事"
    1. 作业提交给协调者时，应当获得一个**唯一的**作业 ID，从 0 开始递增。一个作业 ID 一旦被使用过，就绝不能再被使用。

    2. 你需要实现下面描述的排队行为。

    3. 给定作业 ID 查找作业信息应当高效。

    4. 看看 `rpc/rpc.x` 中的 RPC 定义，了解提交作业时你会得到哪些信息。请记住，字符串这类分配出来的缓冲区在 RPC 返回后就会被释放；所以如果你想让它们在单次 RPC 调用之后仍留在你的数据结构里，就需要用 `strdup`、`memcpy` 之类的函数复制一份。

仔细想想你会用什么样的数据结构来管理每个作业的状态，以及它在作业队列中的位置。想清楚数据结构之后，把它们写成 C 代码。

设计良好的数据结构会让其余代码的实现与调试容易得多，因此我们建议你在这一部分花些时间。随着作业推进，随时可以迭代改进你的数据结构。

!!! tip "推荐使用 GLib 并优先考虑简单"
    我们推荐使用 [GLib](https://docs.gtk.org/glib/index.html)，这是一个通用工具库，已经为你实现了若干有用的数据结构。具体来说，你可能会觉得 [`GList`](https://docs.gtk.org/glib/struct.List.html)、[`GHashTable`](https://docs.gtk.org/glib/struct.HashTable.html) 和 [`GQueue`](https://docs.gtk.org/glib/struct.Queue.html) 在这里很有用。

    尽可能以简单为设计目标。我们不考查你的效率，所以请找一个既不太难实现、又能满足给定约束的方案。如果你不确定该怎么做，欢迎来 OH —— 我们很乐意回答任何设计问题。

#### 代码片段（Code snippets）

下面是一些在实现排队逻辑时可能用得上的代码片段。

##### 操作整数列表（Manipulating a list of integers）

```c
GList* list = NULL;

/* `GList` 通常存放指针，所以插入时要把整数转换成指针。 */
list = g_list_append(list, GINT_TO_POINTER(5));
list = g_list_append(list, GINT_TO_POINTER(7));
list = g_list_append(list, GINT_TO_POINTER(1));

/* 输出 "5 7 1 " */
for (GList* elem = list; elem; elem = elem->next) {
  int value = GPOINTER_TO_INT(elem->data); /* 把 data 转换回整数。 */
  printf("%d ", value);
}
```

##### 哈希表的初始化、插入与查询（Hash table initialization, insertion, and lookup）

```c
typedef struct {
  int a;
  char* b;
} value;

GHashTable* ht = g_hash_table_new_full(g_direct_hash, g_direct_equal, NULL, NULL);

value* val = malloc(sizeof(value)); /* 存到堆上，因为哈希表只保存指针。 */
val->a = 1;
val->b = "hi";

g_hash_table_insert(ht, GINT_TO_POINTER(5), val);

value* lookup_val = g_hash_table_lookup(ht, GINT_TO_POINTER(5));

assert(val == lookup_val); /* 查询返回的就是插入时那个指针。 */
```

### 作业排队（Job queueing）

客户端可能向协调者提交多个作业。协调者应当按**先来先服务（first-come-first-served）** 的方式、即按收到作业的顺序来排定优先级。也就是说，如果作业 1 先于作业 2 提交，那么作业 1 的任务就应当优先于作业 2 的任务。

然而，协调者**绝不应该浪费时间**：只要有可用的任务，工作者就不该闲着。

下面是一些例子。假定作业 1 先于作业 2 提交，作业 2 又先于作业 3 提交。假定每个作业都有 10 个 map 任务和 5 个 reduce 任务，且所有工作者初始都空闲。

- 如果集群里只有一个工作者，它应当依次完成作业 1 的 map 任务、作业 1 的 reduce 任务、作业 2 的 map 任务、作业 2 的 reduce 任务，依此类推。

- 如果集群里有 20 个工作者，其中 10 个应被分配作业 1 的 map 任务，接下来 10 个应被分配作业 2 的 map 任务。即使作业 1 还没完成，我们也不希望工作者在等待其他任务完成时空闲。

- 假设有 20 个工作者，作业 1 的 10 个 map 任务都已完成。5 个工作者在做作业 1 最后 5 个 reduce 任务，其余的在做作业 2 与作业 3 的 map 任务。现在假设某个正在执行 reduce 任务的工作者死掉了。一旦协调者判定该工作者已死，重新执行该工作者的任务就应当优先于作业 2 与作业 3 的任务。

    这里不要实现「抢占（pre-emption）」；只需把作业 1 的任务分配给下一个空闲的工作者。也就是说，不要为了让它去跑优先级更高的作业 1 任务而打断正在做其他任务的工作者。

不要过度思考排队；这些例子听起来可能很复杂，但期望的行为其实很简单：**每个工作者都应当被分配到第一个可用的任务**。只有当一个作业的所有 map 任务都完成后，它的 reduce 任务才变得「可用」。

想一想如何用你早先设计的数据结构来实现这种排队行为。如有必要，修改你的数据结构。

### SUBMIT_JOB RPC

现在你要实现 `SUBMIT_JOB` RPC，让客户端可以把作业排入 MapReduce 集群。

协议定义已经在 `rpc/rpc.x` 中提供给你了：

```
typedef string path<>;

struct submit_job_request {
  path files<>; 
  path output_dir;
  string app<>;
  int n_reduce;
  char args<>;
};
typedef struct submit_job_request submit_job_request;

program COORDINATOR {
  version COORDINATOR_V1 {
    ...
    int SUBMIT_JOB(submit_job_request) = 2;
    ...
  } = 1;
} = 0x20000001;
```

!!! tip "先跑一遍 make，看看自动生成的 rpc.h"
    先运行 `make`、再看一眼自动生成的 `rpc.h` 文件，会有助于理解这些定义如何被翻译成 C。注意 `<>` 表示变长数组：例如 `char args<>` 表示变长字符数组，而 `path files<>` 是变长字符串数组（`path` 类型本身就是变长字符串）。

在协调者上实现 `submit_job_1_svc` 存根（stub），为新作业建立相关的数据结构。

这一部分你应当只需要修改 `coordinator/` 文件夹下的文件。你的 RPC 实现需要做到：

- 分配并返回唯一的作业 ID（从 0 开始递增）

- 记录作业当前在队列中的顺序

- 以能按作业 ID 快速查找的方式存储作业信息

- 校验提供的应用名

合法的作业 ID 应当是非负整数。如果作业非法（具体地说，如果提供的 `app` 不存在），就返回一个负的作业 ID。你可以用 `app/app.h` 中的 `get_app` 函数检查应用是否存在。

`submit_job_request` 的 `args` 字段是一串字节。它应当作为 `aux` 参数传给应用的 `map` 与 `reduce` 函数。不同应用可能对 `args` 有不同的解释；你不应以任何方式修改 `args`。

回想一下 `map` 与 `reduce` 函数的签名，它们定义在 `lib/lib.h` 与 `app/app.h` 中：

```
typedef struct {
  ssize_t length;
  char* buffer;
} sized_buffer;

typedef key_value_array (*map_fn)(key_value, sized_buffer);
typedef key_value (*reduce_fn)(sized_buffer, key_value_array, sized_buffer);
```

### POLL_JOB RPC

现在你要实现 `POLL_JOB` RPC，让客户端可以检查作业的状态。

协议定义已经在 `rpc/rpc.x` 中提供给你了：

```

struct poll_job_reply {
  bool done;
  bool failed;
  bool invalid_job_id;
};
typedef struct poll_job_reply poll_job_reply;

program COORDINATOR {
  version COORDINATOR_V1 {
    ...
    poll_job_reply POLL_JOB(int) = 3;
    ...
  } = 1;
} = 0x20000001;
```

在协调者上实现 `poll_job_1_svc` 存根，返回相关作业的当前状态。目前，你的响应里 `done` 总是 `false`、`failed` 也是 `false`，除非收到的 `job_id` 非法 —— 那种情况下你应当返回 `invalid_job_id = true`。不过我们建议你现在就把数据结构改好，使得在做作业其他部分时，只需对 `poll_job_1_svc` 做最少的直接改动。

!!! warning "POLL_JOB 实现错了，后面全挂"
    如果 `POLL_JOB` 实现错误，即使你完成了后面的部分，也很可能通不过任何自动评分器测试，因为测试正是用这个 RPC 来判断已提交的作业是否成功完成。

    另外请记住，此时你通不过任何测试，因为所有测试都依赖你将在 [Tasks](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) 一节中实现的功能。

---

## 任务（Tasks）

<!-- 原文页面：docs/tasks/ -->

在这一部分，你要实现基本 MapReduce 系统的其余部分。具体来说，你要实现把 map 任务与 reduce 任务分发给工作者。

!!! warning "检查点 1 截止时间"
    本任务必须在检查点 1 的截止时间之前完成，才能拿到这一部分的满分（更多信息见 Ed）。

### 接收任务（Receiving tasks）

现在你要实现 `GET_TASK` RPC，使工作者能够完成已提交作业对应的任务。

协议定义已经在 `rpc/rpc.x` 中提供给你了：

```
struct get_task_reply {
  int job_id;
  int task;
  path file;
  path output_dir;
  string app<>;
  int n_reduce;
  int n_map;
  bool reduce;
  bool wait;
  char args<>;
};
typedef struct get_task_reply get_task_reply;

program COORDINATOR {
  version COORDINATOR_V1 {
    ...
    get_task_reply GET_TASK(void) = 4;
    ...
  } = 1;
} = 0x20000001;
```

没有在执行任务的工作者每 `WAIT_TIME_MS` 毫秒向协调者轮询一次任务。当某个工作者发来请求时，协调者应当按正确的队列顺序分配下一个任务。在所有 map 任务完成之前，它不应分配任何 reduce 任务；也不应把任何任务同时分配给多个工作者。

对任意给定作业，你总共需要分配 `n_map + n_reduce` 个任务。具体来说，你要分配 map 任务 `0 <= map_task_id < n_map` 和 reduce 任务 `0 <= reduce_task_id < n_reduce`。

你还需要用相关作业的相应信息填充 `struct get_task_reply` 的各个字段。**请记住，不能让任何字符串保持为 `NULL` 指针，否则 RPC 存根在序列化响应时会段错误。** 具体来说，你的 RPC 实现必须做到：

- 把 `task` 设为 `0` 到 `n_map-1`（含两端）之间的 map 任务编号，或 `0` 到 `n_reduce-1`（含两端）之间的 reduce 任务编号。

- 对 map 任务，把 `file` 设为要处理的文件。

- 如果某个任务应当被执行，把 `wait` 设为 `false`。

- 如果分配到的任务是 map 任务，把 `reduce` 设为 `false`。

- 把 `job_id`、`output_dir`、`app`、`n_reduce`、`n_map` 和 `args` 设为当前作业对应的参数。

做完之后，插入日志语句，对任务是否被正确分配做基本检查（sanity check）。

### 完成任务（Finishing tasks）

如果一个任务完成（无论成功与否），工作者会向协调者发送 `FINISH_TASK` RPC。

协议定义已经在 `rpc/rpc.x` 中提供给你了：

```
struct finish_task_request {
  int job_id;
  int task;
  bool reduce;
  bool success;
};
typedef struct finish_task_request finish_task_request;

program COORDINATOR {
  version COORDINATOR_V1 {
    ...
    void FINISH_TASK(finish_task_request) = 5;
    ...
  } = 1;
} = 0x20000001;
```

一旦协调者得知某个任务完成，就应更新自己的数据结构。当一个作业的所有 map 任务都完成后，协调者应开始分配 reduce 任务。当一个作业的所有 map 与 reduce 任务都完成后，协调者应把该作业标记为完成。之后对 `POLL_JOB` RPC 的调用应当返回 `done = true` 与 `failed = false`。

如果协调者收到一个失败的任务（即 `success = false`），它应当把相应作业标记为失败，并停止为该作业分配任务。之后对 `POLL_JOB` 的调用应当返回 `done = true` 与 `failed = true`。

### 自动评分器（Autograder）

此时你应当能通过检查点中的所有测试（可能还包括 `map-error` 与 `reduce-error` 测试）。如果你能通过 `map-*` 与 `reduce-*` 系列测试，却通不过基本的 `wc`、`grep` 和 `vertex-degree` 测试，那很可能是存在只在有多个并行工作者时才会暴露的问题。

---

## 容错（Fault tolerance）

<!-- 原文页面：docs/fault-tolerance/ -->

在这一部分，你通过实现容错来完成你的 MapReduce 系统。具体来说，你要更新协调者，使其能处理工作者崩溃与失败。

你应当这样处理工作者崩溃：检测某个工作者已经失败，并把相关任务重新分配给其他工作者。在本系统中，如果某个工作者未能在 `TASK_TIMEOUT_SECS` 秒内完成分配给它的任务，我们就认为它失败了。

### 工作者崩溃（Worker crashes）

你的协调者应当能判断某个工作者是否已经死亡。这应当通过检查「某个未完成的任务是否是在超过 `TASK_TIMEOUT_SECS` 秒之前被分配出去的」来实现。

已完成的任务不应被重新分配，因为它们的输出已经存在磁盘上。

由于我们定义的等待时间恰好都是整秒的倍数，你可以使用 `time.h`。下面给出一个例子：

```c
#include <stdio.h>
#include <time.h>
#include <unistd.h>

int main () {
   time_t start = time(NULL);
   sleep(5);
   printf("Seconds since start of program = %ld\n", time(NULL) - start);
   return 0;
}
```

!!! tip "更精确的等待（可选）"
    虽然我们不会测试你等待时间的精确度，但如果你想支持毫秒级的等待时间，下面的代码片段可能对你有用。**请记住，提高等待时间的精度完全是可选的。**

    ```c
    #include <sys/time.h>

    suseconds_t micros_elapsed(struct timeval time) {
      struct timeval current_time;
      gettimeofday(&current_time, NULL);
      return (current_time.tv_sec - time.tv_sec) * 1000000 + current_time.tv_usec - time.tv_usec;
    }
    ```

为了有效使用它，你的协调者还需要记录每个 map 或 reduce 任务是在何时被分配的。修改你的数据结构，用 `time_t` 或 `struct time_val` 记录每个任务的分配时间，并用 `time` 或 `get_time_of_day` 函数适时更新该字段。

做完这些之后，实现「把在 `TASK_TIMEOUT_SECS` 秒内未完成的任务重新分配出去」的逻辑。

!!! example "协调者如何判定工作者已死（把上面的规则展开成时间线）"
    1. 在时刻 `T`，协调者把某个任务分配给工作者 A，并记下分配时间为 `T`。

    2. 工作者 A 崩溃，从此不再发送 `FINISH_TASK`。

    3. 到了时刻 `T + TASK_TIMEOUT_SECS`，该任务仍未完成，且它的分配时间距今已超过 `TASK_TIMEOUT_SECS` 秒 —— 协调者据此认定工作者 A 已死。

    4. 协调者把这个任务重新放回「可分配」状态，交给下一个来 `GET_TASK` 的存活工作者。

    5. 已完成的任务不参与上述判定：它们的输出已经在磁盘上，不需要重算。

### 作业失败（Job failures）

如果发生了无法修复的错误，作业就应当失败。也就是说，不再为该作业分配任何任务，并且用 `POLL_JOB` RPC 轮询该作业状态时应返回 `done = true` 与 `failed = true`。

应当让作业立即失败的典型错误包括：

- 找不到或打不开某个输入文件

- 无法写入某个输出文件

- 从应用的 `map` 或 `reduce` 函数收到错误

这部分的工作者侧已经实现好了：它会在 `FINISH_TASK` RPC 中把 `success` 设为 `false`，以此通知协调者发生了无法修复的错误。

你可能在上一部分已经实现了这一点；如果没有，请修改你的 `FINISH_TASK` RPC，补上协调者侧的这一功能。

### 调试（Debugging）

容错很难调试，因为它依赖时序。一些技巧见 [测试与调试（Testing and debugging）](https://cs162.org/static/hw/hw-map-reduce/docs/background/development/#testing-and-debugging) 一节。

### 自动评分器（Autograder）

完成这一部分后，你应当能通过所有自动评分器测试。

---

## 结语（Conclusion）

<!-- 原文页面：docs/conclusion/ -->

恭喜你完成本作业！下面是一些可选的、不计分的改进，你可以用它来完善你的 MapReduce 系统。

这些只是好玩，不提供任何额外加分。

### 加入 Rust 版本中的特性（Adding features from the Rust version）

本作业的 [Rust 版本](https://cs162.org/static/hw/hw-map-reduce-rs/) 带有心跳（heartbeat），用来避免重新分配那些耗时很长的任务；它还使用内存缓冲区存放中间结果，使集群更接近真实情况（中间结果通常并不写入全局文件系统）。看看 Rust 版的题面，看能否把这些想法融进你的实现。

你可以新增额外的 RPC 来处理这些需求，也可以修改已有的 RPC。你可能会想把 Rust 版的 RPC 作为起点看一看。

### MapReduce 应用（MapReduce applications）

试试实现你自己的 MapReduce 应用！你可以从 MapReduce 论文里获得灵感。

看看 `src/app/grep.rs` 与 `src/app/wc.rs`，了解如何把一个 MapReduce 应用接入我们提供的框架。你还需要修改 `src/app/mod.rs`，让工作者能找到你的新应用。

---

## 原文页面索引

1. [HW 5: Map Reduce](https://cs162.org/static/hw/hw-map-reduce/) — 主页（概述、组成部分、开始）
2. [Background](https://cs162.org/static/hw/hw-map-reduce/docs/background/) — 背景总览页（仅含目录）
3. [RPC](https://cs162.org/static/hw/hw-map-reduce/docs/background/rpc/)
4. [MapReduce cluster](https://cs162.org/static/hw/hw-map-reduce/docs/background/map-reduce/) — 工作流程与容错
5. [Code](https://cs162.org/static/hw/hw-map-reduce/docs/background/code/) — 代码目录结构与各目录说明
6. [Development](https://cs162.org/static/hw/hw-map-reduce/docs/background/development/) — 用法、测试与调试、详细测试拆解
7. [General tips](https://cs162.org/static/hw/hw-map-reduce/docs/background/general_tips/)
8. [Example MapReduce job](https://cs162.org/static/hw/hw-map-reduce/docs/example/)
9. [Job submission](https://cs162.org/static/hw/hw-map-reduce/docs/job-submission/) — 数据结构、作业排队、`SUBMIT_JOB`、`POLL_JOB`
10. [Tasks](https://cs162.org/static/hw/hw-map-reduce/docs/tasks/) — `GET_TASK`、`FINISH_TASK`
11. [Fault tolerance](https://cs162.org/static/hw/hw-map-reduce/docs/fault-tolerance/) — 工作者崩溃、作业失败、调试
12. [Conclusion](https://cs162.org/static/hw/hw-map-reduce/docs/conclusion/)
