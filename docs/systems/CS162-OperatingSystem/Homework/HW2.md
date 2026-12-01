---
title: "HW 2 · Shell（进程控制与管道）"
---

# HW 2: Shell

!!! info "原文与说明"
    本文是 [CS 162 HW 2: Shell](https://cs162.org/static/hw/hw-shell/) 的中文翻译。
    原文由 Shell 主页与 Directory commands / Program execution / Path resolution / Redirection / Pipes / Signal handling（含 Example: shells in shells、Process groups、Foreground terminal、Overview of signals、Task 五个子页面）/ Foreground and background processes（含 Background processes、Foreground/background switching）/ Testing / Submission 共 17 个页面组成，此处按官方侧边栏顺序合并为一篇，逐页对应，未删减小节、清单、代码块与提示。
    代码、命令、函数名、文件名与 URL 保持原样；原文中的站内相对链接与图片已补全为 `https://cs162.org/...` 下的绝对地址。如与英文原文有出入，以英文原文为准。
    原文版权归 CS 162 staff 所有。

!!! abstract "这个作业要做什么"
    - 从零构建一个类似 `bash` 的 shell，借此理解操作系统暴露给用户程序的接口：文件管理与进程管理。
    - 加两个内置命令（built-in）：`pwd` 打印当前工作目录，`cd` 切换当前工作目录。
    - 用 `fork` + `exec` 家族执行外部程序，并**自己实现 `PATH` 解析**（禁用 `execvp`）。
    - 支持 `<` / `>` 重定向标准输入与标准输出。
    - 用 `pipe` + `dup2` 支持**任意多个**管道串联。
    - 正确处理 `Ctrl-C` / `Ctrl-Z`：让每个子进程进入自己的进程组并成为终端的前台进程组，使停止信号只影响前台程序而不影响 shell 本身。
    - （加分部分，1.5 分）用 `&` 运行后台进程、新增 `wait` 内置命令，以及 `fg` / `bg` 前后台切换。
    - 用 `test.sh` 做基本测试，然后把改动 push 到仓库触发自动评分器。

!!! warning "开始前请记住"
    - **绝对不要使用 `execvp`**：自动评分器会搜索这个词，只要出现你就拿不到分。请用 `execv` 自己实现 `PATH` 解析。
    - 解析只用 `tokenizer.h` 提供的能力，不需要支持它不支持的解析特性。
    - 重定向**不需要**支持内置命令，**不需要**支持 stderr，也**不需要**支持追加（`>>`）。
    - 管道必须支持任意多个串联；**所有管道 fd 都必须关闭**，否则进程会挂起。
    - 加分（EC）部分 staff 在 office hour 不答疑，Ed 上相关回答也会非常有限；EC 的分值未必与耗时成正比。
    - 代码里不要留多余的、调试用的打印语句，以免干扰自动评分器。

<!-- 原文页面：./ -->
## 概述（Introduction）

在本作业中，你将构建一个 shell，类似你在 CS 162 虚拟机上使用的 `bash` shell。当你在计算机上打开终端窗口时，你运行的其实就是一个 shell 程序——在你的 VM 上它是 `bash`。shell 的用途是为用户提供一个访问操作系统服务的接口，这些服务包括文件管理与进程管理。`sh`（Bourne shell）是最初的 Unix shell，如今可用的 shell 有许多不同的流派。其他例子包括 `ksh`（Korn shell）、`tcsh`（TENEX C shell）与 `zsh`（Z shell）。shell 可以是交互式的，也可以是非交互式的。

例如，当你运行一个 `bash` 脚本时，你就是在非交互地使用 `bash`。而在不带参数调用 `bash`，或显式提供 `-i` 标志时，`bash` 是交互式的。操作系统内核为构建 shell 提供了文档齐全的接口。通过构建你自己的 shell，你会更熟悉这些接口，并且很可能也会对其他 shell 有更多了解。

### 开始（Getting started）

首先，登录你的开发环境并获取起始代码。

```
cd ~/code/personal/
git pull staff main
cd hw-shell 
```

我们已经为你的 shell 添加了起始代码，其中包含一个字符串分词器（tokenizer），它把字符串切分成单词。要运行这个 shell，执行：

```
cd ~/code/personal/hw-shell
make
./shell
```

<!-- 原文页面：docs/directory-commands/ -->
## 目录命令（Directory commands）

你 shell 的骨架代码里有一个用于“内置”（built-in）命令的**分发器**（dispatcher）。每个 shell 都需要支持若干内置命令，它们是 shell 自身的函数，而不是外部程序。例如，`exit` 命令必须实现为内置命令，因为它要退出 shell 本身。到目前为止，只支持两个内置命令：`?`（调出帮助菜单）与 `exit`（退出 shell）。

新增一个内置命令 `pwd`，把当前工作目录打印到标准输出。然后新增一个内置命令 `cd`，它接受一个参数——一个目录路径——并把当前工作目录切换到该目录。你可能会发现 `chdir` 与 `getcwd` 这两个系统调用很有用。

!!! tip "查 man 手册"
    原文在此提醒：用法细节请查阅 man 手册（Check out man pages for usage details）。

<!-- 原文页面：docs/program-execution/ -->
## 程序执行（Program Execution）

如果你现在往 shell 里输入一个不是内置命令的东西，你会看到一条消息，说 shell 不知道如何执行程序。修改你的 shell，使其在用户输入程序时能够执行它们。命令的第一个单词是程序的名字，其余的单词是该程序的命令行参数。

你可以假设命令的第一个单词是**程序的完整路径**。所以你不能只运行 `wc`，而要运行 `/usr/bin/wc`。在接下来的几部分中，你将实现对 `wc` 这类简单程序名的支持。不过，只支持完整路径也能让你通过一部分自动评分器测试。

你应当使用 `tokenizer.h` 中给出的函数把输入文本切分成单词。你不需要支持 `tokenizer.h` 不支持的任何解析特性。当你的 shell 需要执行一个程序时，它应当 fork 出一个子进程，由该子进程调用 `exec` 家族中的某个函数来运行新程序。**你不得使用 `execvp`**（见[路径解析（Path resolution）](https://cs162.org/static/hw/hw-shell/docs/path-resolution/)）。父进程应当等到子进程结束后，再继续监听更多命令。

实现好这个功能后，你应当能够执行程序了。

!!! example "运行 `/usr/bin/wc`"
    ```
    ./shell
    0: /usr/bin/wc shell.c
        77      262     1843 shell.c
    1: exit
    ```

<!-- 原文页面：docs/path-resolution/ -->
## 路径解析（Path resolution）

你大概已经发现，上一部分里测试 shell 很痛苦，因为每个程序都得敲完整路径。幸运的是，每个程序（包括你的 shell 程序）都能访问一组**环境变量**（environment variable），其结构是一张从字符串键到字符串值的哈希表。其中一个环境变量就是 `PATH`。你可以打印出你开发环境的 `PATH` 变量：

```
echo $PATH
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:...
```

当 `bash` 或任何其他 shell 执行 `wc` 这样的程序时，它会在 `PATH` 环境变量列出的每个目录里查找名为 `wc` 的程序，并运行它找到的第一个。`PATH` 中的各目录用冒号分隔。你可能会发现 `strtok_r` 函数在解析 `PATH` 字符串时很有用。

修改你的 shell，使其使用环境中的 `PATH` 变量来解析程序名。直接输入可执行文件的完整路径仍应被支持。

!!! warning "不要使用 execvp"
    **不要使用 `execvp`**，因为自动评分器会搜索 `execvp`，一旦发现这个词你就拿不到分数。请改用 `execv`，并自己实现 `PATH` 解析。

<!-- 原文页面：docs/redirection/ -->
## 重定向（Redirection）

运行程序时，从文件提供输入、或把输出定向到文件，都是很有用的。语法 `[process] > [file]` 告诉你的 shell 把该进程的标准输出重定向到一个文件。类似地，语法 `[process] < [file]` 告诉你的 shell 把一个文件的内容喂给该进程的标准输入。

修改你的 shell，使其支持把 stdout 与 stdin 重定向到文件 / 从文件重定向。你不需要为 shell 的内置命令支持重定向。你不需要支持 stderr 重定向，也不需要支持追加到文件（例如 `[process] >> [file]`）。你可以假设特殊字符 `<` 与 `>` 的两侧总有空格。注意，`< [file]` 或 `> [file]` 不会作为参数传给程序（也就是说，你不会在 `shell.c` 中 `main` 函数的 `argv` 参数里找到这些字符）。不过，你确实可以通过 `struct tokens* tokens` 访问它们。

### 测试（Testing）

一旦完成实现，就用这个提供的示例测试来检验功能。按下面的说明操作：

!!! example "示例测试：同时重定向 stdin 与 stdout"

    1. 创建一个测试文件 `test_redirection_in`，内容为 `i love pintos and cs162`，然后保存。

    2. 启动你的 shell 可执行文件并运行：

        ```
        ./shell
        0: /usr/bin/wc < test_redirection_in > test_redirection_out
        1: exit
        ```

    3. 检查其输出：

        ```
         1  5 24
        ```

    4. 这告诉我们，我们的文件有 1 行、5 个单词、共 24 个字符，符合预期。对于一个仍然正确的解法来说，这里的数字可能有细微出入。如果你发现输出在第三个数字后面还跟着一个 `test_redirection_in`，那就说明第一次重定向出了问题：你的代码是从 infile 读取的，而不是从 stdin 获取的。我们建议在提交给自动评分器*之前*，用这个测试以及你自己想出的其他简化变体来测试重定向。

<!-- 原文页面：docs/pipes/ -->
## 管道（Pipes）

### 任务（Task）

另一些时候，把一个程序的输出作为另一个程序的输入会很有用。语法 `[process A] |[process B]` 告诉你的 shell 把进程 A 的输出管道接到进程 B 的输入。换句话说，程序 A 的输出成为程序 B 的输入。

修改你的 shell，使其支持程序之间的管道。你可以假设特殊字符 `|` 的两侧总有空格。

你必须支持**任意多个**管道串联，如下例所示。

```
[process A] | [process B] | [process C]
```

要实现 shell 的这一部分，你需要使用 `pipe` 系统调用。下面提供了关于该系统调用如何工作的解释。历史上，本作业的这一部分一直是学生实现起来最困难的部分，原因是学生没有完全理解创建管道时到底发生了什么。因此，我们**强烈建议**你先在概念层面完全理解管道如何工作，然后再开始写代码。**课程 staff 保留以下权利：如果有证据表明你没有先尝试理解下面列出的基本概念就开始写代码，我们将不帮你调试代码。**

### 背景（Background）

管道是一种进程间通信（inter-process communication）机制：一个进程向管道的“写端”（write end）写，另一个进程从“读端”（read end）读。本作业不要求你理解管道的实现细节。

#### `pipe` 系统调用如何工作

要在代码里创建一个管道，我们使用 `pipe` 系统调用：`int pipe(int fds[2])`。

先稍微复习一下：当一个进程打开一个普通文件（使用 `open` 系统调用）时，会创建一个文件描述（file description），并给它分配一个文件描述符（记住，它只是一个非负整数）。文件描述符与文件描述之间的这种映射存放在该进程的 FDT 中。

另一方面，当一个进程打开一个管道（使用 `pipe` 系统调用）时，会创建**两个**文件描述：一个给读端，一个给写端。调用 `pipe` 之后，`fds[0]` 被设为该管道读端的文件描述符，`fds[1]` 被设为写端的文件描述符。

正如在“普通文件”的情形下 `read` 与 `write` 系统调用作用于文件描述符一样，在这里我们用 `read` 与 `write` 与管道的读端、写端对应的文件描述符交互。

当一个进程尝试从管道读端读时，它会阻塞，直到写端有数据出现（即另一个进程向写端写了数据）。当所有指向该管道写端的文件描述符都已被关闭时，对读端调用 `read` 会返回 `EOF`（即 0）。

管道的容量有限，也就是说它能存的数据有限。当一个进程尝试向写端写、而管道已满（即另一个进程还没有从读端读走数据以“腾空”管道）时，写进程会阻塞。当所有指向该管道读端的文件描述符都已被关闭时，向管道写会引发 `SIGPIPE` 信号。

#### 一个简单管道示例的走查

!!! example "P1 与 P2 的 fd 变化"
    假设我们想让父进程 P1 把数据写进一个管道，并让它的子进程 P2 读出这些数据。

    P1 先创建一个管道，然后用 `fork()` 创建 P2。下图描绘了 P1 与 P2 的 FDT，其中假设 `pipe` 系统调用把 FD 3 和 FD 4 分别设为指向管道读端和写端。记住，由于 P2 是用 `fork()` 创建的，P1 与 P2 拥有完全相同的 FDT，指向相同的文件描述。

    ![pipe_diagram](https://cs162.org/static/hw/hw-shell/assets/images/pipe.jpg)

    P1 调用 `close(3)`，P2 调用 `close(4)`。现在 P1 只剩一个打开的文件描述符指向管道写端，P2 也只剩一个打开的描述符指向读端。P1 可以愉快地向写端写数据，而 P2 会继续读这些数据，直到下列两种情况之一发生：

    1. P1 选择停止发送数据，此时 P1 只需调用 `close(4)`。

    2. P2 选择停止从管道读取，此时 P2 只需调用 `close(3)`。

    在情况 1 中，P1 关闭自己的写端 FD 之后，P2 会被告知没有东西可读了（`read` 系统调用将返回读到 0 字节），因此它不会无限阻塞。在情况 2 中，P2 关闭自己的读端 FD 之后，P1 会被告知已经没有人读这些数据了（通过 `SIGPIPE` 信号，P1 可以选择优雅地处理它以免退出），因此它也不会阻塞。

    ![pipe_diagram_2](https://cs162.org/static/hw/hw-shell/assets/images/pipe2.jpg)

**上文里写进程关闭自己的读端 FD、读进程关闭自己的写端 FD 这两步极其重要**。我们分别来考虑每一步为何重要。

回想一下：只要还有打开的文件描述符指向写端，从管道读取的进程就会一直期待写端出现数据。因此，如果 P2 不调用 `close(4)`，那么即使 P1 已经把数据发完并关闭了自己的写端 FD，P2 也会继续挂在那里，等待永远不会到来的数据。

类似地，考虑 P1 不调用 `close(3)` 的情形。假设在这个场景里，P1 的任务就是不断向管道写数据，直到不再有任何进程从管道读取。想一下当 P2 在某个时刻结束执行时会发生什么。P2 退出时，它所有的 FD 都会被关闭。然而，P1 的 FDT 中仍然有一个指向管道读端的打开 FD，所以 P1 以为还有进程在从管道读数据。P1 继续向管道写数据，最终管道被完全填满，因为已经没有读者来“腾空”它了。当 P1 尝试向已满的管道写时，它就会被无限期阻塞。

#### 实现管道的推荐做法

假设用户输入的命令涉及创建 `n` 个进程，其中进程 `i` 把进程 `i - 1` 的输出当作自己的 `stdin`，并把它的 `stdout` 送进进程 `i + 1` 的 `stdin`。有 `n` 个进程意味着我们需要 `n - 1` 个管道。

1. 在 shell 进程中创建一个包含 `n - 1` 个管道的数组。我们把这个数组叫作 `pipe_arr`。

2. 用一个 for 循环 `fork()` 出 `n` 个子进程。

3. 对每个下标 `i`（第一个和最后一个除外，它们是边界情况），进程 `i` 把它的 `stdin` FD（0）改为指向 `pipe_arr[i - 1]` 的读端，并把它的 `stdout` FD（1）改为指向 `pipe_arr[i]` 的写端。`dup2` 系统调用在这里会很有用。这里的思路是：对每个下标 `i`（边界情况除外），进程 `i` 负责向 `pipe_arr` 中的第 `i` 个管道写。因为每个进程都这么做，进程 `i` 就能从 `pipe_arr[i - 1]` 的读端读到进程 `i - 1` 写出的数据。

4. 改完 `stdin` 与 `stdout` 之后，进程 `i` **必须关闭它所有的管道 FD**。如果不关闭这些 FD，**该进程会挂起**，原因见上一节。关闭所有这些管道 FD 之后，由于用了 `dup2`，该进程仍然可以访问相应管道的一个读端 FD 和一个写端 FD。

5. shell 进程也需要关闭所有管道 FD，因为它完全用不到它们（记住，管道只由子进程使用）。

希望这些指引能让你实现管道时相对省心。记住，如果你的代码出现挂起问题，很可能是因为你没有关闭所有必要的管道 FD。

!!! note "译者注"
    调试管道挂起时，第一件事就是数一数每个进程（包括 shell 自己）手里还有哪些管道 FD 没关。`lsof -p <pid>` 或 `ls -l /proc/<pid>/fd` 可以直接把每个进程的 FDT 列出来，比只看代码更可靠。

<!-- 原文页面：docs/signal-handling/ -->
## 信号处理（Signal handling）

大多数 shell 让你用特殊按键停住或暂停进程。这些特殊按键，例如 `Ctrl-C` 或 `Ctrl-Z`，是通过向 shell 的子进程发送信号（signal）来工作的。例如，按下 `CTRL-C` 会发送 `SIGINT` 信号，它通常会终止当前程序；按下 `CTRL-Z` 会发送 `SIGTSTP` 信号，它通常会把当前程序送到后台。

回想一下，你的终端窗口本身就在运行一个 shell 程序。shell 必须确保这些按键不会把 shell 程序本身停掉。如果你现在就在自己做的 shell 里按这些键，信号会直接发送给 shell 进程本身。这意味着，比方说，尝试对你 shell 的某个子进程按 `CTRL-Z`，也会把 shell 本身停掉。我们希望这些信号只影响我们的 shell 所创建的子进程，即使你的 shell 处于空闲状态也是如此。

原文此页还列出了下面 5 个子页面（顺序与官方侧边栏一致），译文依次展开为后续小节：

- [示例：shell 里套 shell（Example: shells in shells）](https://cs162.org/static/hw/hw-shell/docs/signal-handling/shells-in-shells/)
- [进程组（Process groups）](https://cs162.org/static/hw/hw-shell/docs/signal-handling/process-groups/)
- [前台终端（Foreground terminal）](https://cs162.org/static/hw/hw-shell/docs/signal-handling/foreground-terminal/)
- [信号总览（Overview of signals）](https://cs162.org/static/hw/hw-shell/docs/signal-handling/signals/)
- [任务（Task）](https://cs162.org/static/hw/hw-shell/docs/signal-handling/task/)

<!-- 原文页面：docs/signal-handling/shells-in-shells/ -->
### 示例：shell 里套 shell

在你的 Docker 环境里，你将执行一小串命令，以便更好地理解正确的行为。我们主要会用到两个命令：`ps` 与 `jobs`。回想一下，`ps` 给出系统中所有正在运行的进程的信息，而 `jobs` 给出当前 shell 正在管理的作业列表。在你的终端里输入下列命令，你应当看到类似的行为：

```
workspace $ ps
PID TTY TIME CMD
20970 ttys002 0:01.30 bash
workspace $ sh
$ ps
PID TTY TIME CMD
20970 ttys002 0:00.63 bash
22323 ttys004 0:00.01 sh
```

到这一步，我们已经在 `bash` shell 里启动了一个 `sh` shell。

```
$ cat
hello
hello
world
world
^Z
[1]+ Stopped(SIGTSTP) cat
$ ps
PID TTY TIME CMD
20970 ttys004 0:00.63 bash
22323 ttys004 0:00.02 sh
22328 ttys004 0:00.01 cat
```

注意，在 `cat` 程序运行时发送 `CTRL-Z`，既没有挂起 `sh` 程序，也没有挂起 `bash` 程序。

查看过 `jobs` 的输出之后，用 `CTRL-C` 停掉 `cat` 程序。

```
$ jobs
[1]+ Stopped(SIGTSTP) cat
$ fg
cat
^C
$ exit

workspace $ ps
PID TTY TIME CMD
20970 ttys004 0:00.65 bash
```

由于 `exit` 会终止 shell，我们便终止了 `sh` 程序。再输入一次 `exit`，你的终端就会关闭。

在解释如何实现这一效果之前，我们先讨论一些更多的操作系统概念。

<!-- 原文页面：docs/signal-handling/process-groups/ -->
### 进程组（Process groups）

我们已经明确，每个进程都有一个唯一的进程 ID（pid）。每个进程还有一个（可能不唯一的）进程组 ID（pgid），默认情况下它与父进程的 pgid 相同。进程可以用 `getpgid()`、`setpgid()`、`getpgrp()` 或 `setpgrp()` 获取与设置自己的进程组 ID。更多信息见 man 手册。

请记住，当你的 shell 启动一个新程序时，该程序可能需要多个进程才能正常工作。这些进程都会继承最初那个进程的同一个进程组 ID。因此，把每个 shell 子进程放进它自己的进程组，可能会让你的簿记工作更简单。当你把每个子进程移入它自己的进程组时，pgid 应当等于 pid。

<!-- 原文页面：docs/signal-handling/foreground-terminal/ -->
### 前台终端（Foreground terminal）

每个终端都关联了一个“前台”（foreground）进程组 ID。当你按下 `CTRL-C` 时，你的终端会向前台进程组中的每个进程发送信号。你可以用 `tcsetpgrp(int fd, pid_t pgrp)` 改变哪个进程组位于某个终端的前台。`fd` 应当是 0，即“标准输入”。

<!-- 原文页面：docs/signal-handling/signals/ -->
### 信号总览（Overview of signals）

信号是异步投递给进程的消息。它们用信号编号来标识，但也有人类较易读的名字，全都以 `SIG` 开头。常见的一些包括：

`SIGINT`

> 当你按下 `CTRL-C` 时投递。默认情况下，它会终止程序。

`SIGQUIT`

> 当你按下 `CTRL-\` 时投递。默认情况下，它也会终止程序，但程序会把这个信号看得比 `SIGINT` 更严重。这个信号还会在退出前尝试生成程序的核心转储（core dump）。

`SIGKILL`

> 这个信号没有键盘快捷键。它会强制终止程序，且无法被程序覆盖（override）。

`SIGTERM`

> 这个信号也没有键盘快捷键。它的行为与 `SIGQUIT` 相同。

`SIGTSTP`

> 当你按下 `CTRL-Z` 时投递。默认情况下，它会暂停程序。在 `bash` 中，如果你按下 `CTRL-Z`，当前程序会被暂停，而 `bash`（它能检测到你暂停了当前程序）会开始接受更多命令。

`SIGCONT`

> 当你在 `bash` 中运行 `fg` 或 `fg %NUMBER` 时投递。这个信号会恢复被暂停的程序。

`SIGTTIN`

> 投递给正在尝试从键盘读取输入的后台进程。默认情况下，它会暂停程序，因为后台进程不能从键盘读取输入。当你用 `SIGCONT` 恢复该后台进程并把它放到前台后，它就可以再次尝试从键盘读取输入。

`SIGTTOU`

> 投递给正在尝试向终端控制台写输出的后台进程，但此时另有一个前台进程正在使用该终端。默认行为与 `SIGTTIN` 相同。

!!! note "译者注"
    原文本页与下一页在渲染时把 `SIG_DFL`、`SIG_IGN` 显示成了 `SIG DFL`、`SIG IGN`，把 `CTRL-\` 显示成了 `CTRL-`（下划线在生成页面时被吃掉了）。译文按这几个常量的真实拼写还原。

<!-- 原文页面：docs/signal-handling/task/ -->
### 任务（Task）

在你的 shell 中，你可以用 `kill -XXX PID` 把任意信号发送给进程 ID 为 PID 的进程，其中 `XXX` 是所需信号的人类友好后缀。例如，`kill -TERM PID` 会向进程 ID 为 `PID` 的进程发送 `SIGTERM`。

在 C 中，你可以使用 `sigaction` 系统调用改变当前进程处理信号的方式。shell 基本上应当忽略这些信号中的大多数，而 shell 的子进程应当以默认动作响应。例如，shell 应当忽略 `SIGTTOU`，但子进程不应当忽略。

!!! warning "当心：fork 出来的进程会继承信号处理函数"
    **当心：** fork 出来的进程会继承原进程的信号处理函数（signal handler）。阅读 [`man 2 sigaction`](http://man7.org/linux/man-pages/man2/sigaction.2.html) 与 [`man 7 signal`](http://man7.org/linux/man-pages/man7/signal.7.html) 会提供更多信息。务必看看 `SIG_DFL` 与 `SIG_IGN` 这两个常量。关于进程组与终端信号传递的更多信息，请过一遍这篇[教程](https://cs162.org/static/readings/ic221_s16_lec17.html)。

**你的任务是确保你启动的每个程序都处于它自己的进程组中。当你启动一个进程时，它的进程组应当被放到前台。停止类信号应当只影响被放到前台的程序，而不影响被放到后台的 shell。**

!!! note "注意"
    记住，你的 shell 不应在收到 Ctrl + C 时终止。

<!-- 原文页面：docs/foreground-background/ -->
## 前后台进程（Foreground and background processes，EC）

!!! warning "免责声明（EC）"
    ***免责声明：对于想尝试加分（extra credit）的同学，staff 不会在 office hour 提供与本作业 EC 部分相关问题的帮助，Ed 上对这部分内容的回答也会非常有限。***

    本部分值本作业的 1.5 分加分。在本课程中，加分会在 curve 之后施加，也就是说，分数线的划定不考虑加分，最终成绩会在计入加分之后与这些分数线比较。

    请记住，加分的价值可能与其完成所需的时间不成比例。

原文此页还列出了下面 2 个子页面（顺序与官方侧边栏一致），译文依次展开为后续小节：

- [后台进程（Background processes）](https://cs162.org/static/hw/hw-shell/docs/foreground-background/background-processes/)
- [前后台切换（Foreground/background switching）](https://cs162.org/static/hw/hw-shell/docs/foreground-background/switching/)

<!-- 原文页面：docs/foreground-background/background-processes/ -->
### 后台进程（Background processes）

到目前为止，你的 shell 会等每个程序结束之后再启动下一个。许多 shell 允许你在命令行末尾加上 `&`，从而在后台运行一个命令。后台程序启动之后，shell 允许你启动更多进程，而不必等后台进程结束。

修改你的 shell，使以 `&` 结尾的命令在后台运行。实现这个特性之后，你应当能用 `/bin/ls &` 这样的命令在后台运行程序。

你还应新增一个内置命令 `wait`，它会等到所有后台作业都终止之后才返回到提示符。

你可以假设 `&` 字符的两侧总有空格。你可以假设，如果出现了 `&` 字符，它一定是该行的最后一个词元（token）。

<!-- 原文页面：docs/foreground-background/switching/ -->
### 前后台切换（Foreground/background switching）

大多数 shell 允许把正在运行的进程在前台与后台之间切换。你可以选择性地新增两个内置命令来支持这一点：

`fg [pid]`

> 把 ID 为 `pid` 的进程移到前台。如果该进程此前被暂停，它应当恢复运行。如果没有指定 `pid`，则把最近启动的进程移到前台。

`bg [pid]`

> 恢复一个被暂停的后台进程。如果没有指定 `pid`，则恢复最近启动的进程。

你应当维护一个列表，记录所有现存进程（无论在前台还是后台）及其 pid。在这个列表里，你还应当为每个程序保存一个 `struct termios`，用于存放它的终端设置。

<!-- 原文页面：docs/testing/ -->
## 测试（Testing）

注意，我们在 `test.sh` 里为你提供了一个基本的测试脚本。如果你想运行附带的测试，运行 `bash test.sh`。

你可以随意在 `test.sh` 上继续添加内容，为你的 shell 测试更多功能。

<!-- 原文页面：docs/submission/ -->
## 提交（Submission）

要提交并推送到自动评分器，请把你的改动推送到你的仓库，这应当会触发自动评分器。几分钟之内你就应当收到一封来自自动评分器的邮件。如果你在半小时内没有收到自动评分器的邮件，请通过 Ed 上的私密帖通知 staff。

!!! warning "不要留下调试输出"
    你的代码中不应包含多余的或调试用的打印语句，因为这会干扰自动评分器。

## 原文页面索引

1. [HW 2: Shell](https://cs162.org/static/hw/hw-shell/) — 主页（Introduction / Getting started）
2. [Directory commands](https://cs162.org/static/hw/hw-shell/docs/directory-commands/) — 内置命令 `pwd` / `cd`
3. [Program Execution](https://cs162.org/static/hw/hw-shell/docs/program-execution/) — fork + exec 执行程序
4. [Path resolution](https://cs162.org/static/hw/hw-shell/docs/path-resolution/) — 用 `PATH` 解析程序名
5. [Redirection](https://cs162.org/static/hw/hw-shell/docs/redirection/) — `<` / `>` 重定向及其测试
6. [Pipes](https://cs162.org/static/hw/hw-shell/docs/pipes/) — 管道任务、`pipe` 语义、fd 走查与推荐做法
7. [Signal handling](https://cs162.org/static/hw/hw-shell/docs/signal-handling/) — 信号处理总述
8. [Example: shells in shells](https://cs162.org/static/hw/hw-shell/docs/signal-handling/shells-in-shells/) — 在 `bash` 里套 `sh` 的实测
9. [Process groups](https://cs162.org/static/hw/hw-shell/docs/signal-handling/process-groups/) — 进程组与 pgid
10. [Foreground terminal](https://cs162.org/static/hw/hw-shell/docs/signal-handling/foreground-terminal/) — 终端的前台进程组
11. [Overview of signals](https://cs162.org/static/hw/hw-shell/docs/signal-handling/signals/) — 常见信号一览
12. [Task](https://cs162.org/static/hw/hw-shell/docs/signal-handling/task/) — `sigaction`、进程组与前台化任务
13. [Foreground and background processes (EC)](https://cs162.org/static/hw/hw-shell/docs/foreground-background/) — 加分部分说明
14. [Background processes](https://cs162.org/static/hw/hw-shell/docs/foreground-background/background-processes/) — `&` 与 `wait`
15. [Foreground/background switching](https://cs162.org/static/hw/hw-shell/docs/foreground-background/switching/) — `fg` / `bg`
16. [Testing](https://cs162.org/static/hw/hw-shell/docs/testing/) — `test.sh`
17. [Submission](https://cs162.org/static/hw/hw-shell/docs/submission/) — 提交要求
