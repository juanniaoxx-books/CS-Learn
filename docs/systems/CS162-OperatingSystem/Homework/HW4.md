---
title: "HW 4 · Memory（malloc 与 sbrk）"
---

# HW 4: Memory

!!! info "原文与说明"
    本文是 [CS 162 HW 4: Memory](https://cs162.org/static/hw/hw-memory/) 的中文翻译。
    原文由 Memory 主页与 sbrk（Introduction / Pages / Syscall implementation / Additional information）、
    Library functions（Introduction / Memory allocator）、Submission 等页面组成，此处按官方侧边栏顺序合并为一篇，
    逐节对应，未删减任何小节、清单项、函数原型、代码块与提示。
    代码、命令、函数名、宏、文件名与 URL 保持原样；站内相对链接已补全为 cs162.org 绝对地址，
    图片（`vm.png`、`nomansland.png`、`freelist.png`）使用绝对 URL。
    原文版权归 CS 162 staff 所有。

!!! abstract "这个作业要做什么"
    - 给 Pintos 增加一个新的 **`sbrk` 系统调用**，让用户进程能显式向内核申请更多内存（`brk` 不需要实现）。
    - 在 `struct thread` 中维护每个进程的**堆起始地址**与**段断点（segment break，堆顶）**；堆起点在 `load` 装载完最后一个可装载段之后确定，断点只在响应 `sbrk` 时移动。
    - 用 `palloc` 系列函数从**用户页池**分配页（`PAL_USER`），用 `pagedir_set_page` 把页映射进进程虚拟地址空间；`sbrk` 需要增减页时只在跨页边界时才分配/释放页，失败时回滚并返回 `(void*) -1`。
    - 在 `mm_alloc.c` 中**从零实现一个用户态分配器**：`mm_malloc`、`mm_free`、`mm_realloc`，用带元数据头的双向链表管理堆上的块，采用 **first fit**、块分裂（split）与相邻空闲块合并（coalesce），返回前对分配到的内存**清零**。
    - 两部分各自编译与自测：`pintos/src/memory` 下 `make check`，`mm_alloc` 下 `make`；最后把改动推送到仓库触发自动评分器。

!!! warning "开始前请记住"
    - **这是个人作业。** 不要为了完成本作业而与你的组员共享代码！
    - 必须基于 staff 提供的**骨架代码**（其中含 Project 1 所需功能的最小实现）来完成，**不要**直接用你小组在 Project 1 里的实现。
    - 用户态分配器**必须用 `sbrk` 来获取堆区域**；**不允许**调用标准的 `malloc` / `free` / `realloc` 函数。
    - **不要修改** `mm_alloc.h` 中 `mm_malloc`、`mm_free`、`mm_realloc` 这三个函数的头部（签名）。
    - 本作业**不要求**实现 `brk`，也**不要求**给堆或栈设置硬上限（资源限制不用实现）。
    - 代码中不要留下多余的或调试用的打印语句，它们会干扰自动评分器。

<!-- 原文页面：./ -->

## 概述（Introduction）

你在 Project 1 中实现的 Pintos 用户态有一个重大局限——用户程序里没有任何办法做动态内存分配。目前，用户进程中的所有内存要么是从可执行文件装载进来的（例如代码、全局变量），要么必须分配在栈上。

在这个作业中，你将提供一种让用户进程能显式向 Pintos 内核申请更多内存的机制，并利用这个机制来实现你自己的 `malloc`、`realloc` 和 `free`。

---

### 准备（Getting started）

登录你的虚拟机（VM），从 staff 仓库拉取骨架代码：

```
cd ~/code/personal
git pull staff main
cd hw-memory
```

如果你之前在本地完成过其他作业，记得也运行 `git pull personal main`。

---

<!-- 原文页面：docs/sbrk/ -->

## sbrk

本页是 sbrk 部分的索引，原文只包含下列目录条目（译文按同一顺序展开为后续章节）：

- [简介（Introduction）](https://cs162.org/static/hw/hw-memory/docs/sbrk/introduction/)
- [页（Pages）](https://cs162.org/static/hw/hw-memory/docs/sbrk/pages/)
- [系统调用实现（Syscall implementation）](https://cs162.org/static/hw/hw-memory/docs/sbrk/syscall-implementation/)
- [附加信息（Additional information）](https://cs162.org/static/hw/hw-memory/docs/sbrk/additional-information/)

---

<!-- 原文页面：docs/sbrk/introduction/ -->

## sbrk 简介（Introduction）

作业的这一部分，你需要用 `sbrk` 系统调用来扩展 Pintos，好让你的动态内存分配器能够向操作系统申请内存。

### 编译（Compilation）

要编译这一部分的代码并运行测试：

```
cd ~/code/personal/hw-memory/pintos/src/memory
make check
```

### 骨架代码（Skeleton）

这一部分的代码位于 `hw-memory` 目录下的 `pintos/src` 子目录中。

本作业建立在你于 Project 1 中实现的 Pintos 用户态之上（此外还实现了下面提到的一些其他功能）。不过与 Project 1 不同，**这是个人作业**。你**不应该**为了完成本作业而与组员共享代码！为了简化流程，我们提供了一个 Project 1 所需功能的最小实现，供你完成本作业。这个实现基于较老版本的 Pintos，并不是 Project 1 功能的完整实现——因此，你应当基于起始代码中我们提供的用户态实现来完成本作业，**而不是**使用你小组在 Project 1 中的实现。话虽如此，本作业对 Project 1 的依赖性质是这样的：Pintos 用户态的某些功能必须能正常工作，本作业才算良构（例如，你得能启动一个用户进程，之后它才能向内核申请堆内存）；但你为本作业写的代码并不会直接依赖 Project 1 功能的实现。

起始代码实现了以下内容。

1. 完成 Project Pregame 所需的那一行 `do-nothing` 小技巧。
2. 针对文件描述符 1（`stdout`）的 `write` 系统调用。
3. 每个进程能够 `open`、`read`、`write` 和 `close`**单个**文件。
4. 使用缺页处理程序（page fault handler）对所提供的系统调用做参数校验。
5. Pintos 中 `malloc` / `calloc` / `realloc` / `free` 的实现。

值得注意的是，所提供的起始代码**不**提供在命令行传递参数、exec 新进程、或打开多个文件的能力。我们选择只实现上述这些内容，是为了尽量减少你需要通读的代码量，并简化一些实现（后文会讨论）。

下面是你在这个作业中可能会用到的一些文件。

`threads/palloc.c`

> 页分配器（page allocator）。

`threads/vaddr.h`

> 用于处理 Pintos 中虚拟地址的辅助函数。

`userprog/process.c`

> 装载 ELF 二进制、启动进程，并在上下文切换时切换页表。基于你在 Project User Programs 中的经验，你应当熟悉这段代码。

`userprog/pagedir.c`

> 管理页表。你大概不需要修改这段代码，但可能会想调用其中的一些函数。

`userprog/syscall.c`

> 这是一个基础的系统调用处理程序，实现了上面提到的那些系统调用。

`lib/user/syscall.c`

> 为用户程序提供库函数，使其能在 C 程序中发起系统调用。每个函数都用内联汇编来准备系统调用参数并触发系统调用。我们确实期望你理解系统调用所使用的调用约定（calling convention）。

`lib/user/stdlib.S`

> 为链接进 Pintos 用户应用的 C 标准库提供库函数，即实现 `malloc`、`calloc`、`realloc` 和 `free`。

`lib/syscall-nr.h`

> 这个文件为每个系统调用定义了系统调用号。

**你应当仔细通读 `thread/vaddr.h` 和 `userprog/pagedir.h` 中的函数**，其中很多在本作业中会对你很有用。

!!! note "译者注"
    上面两处路径在原页面中分别写作 `thread/vaddr.h`、`userprog/pagedir.h`，而文件清单里写的是 `threads/vaddr.h`，
    这是原文自身的不一致（Pintos 实际目录名是 `threads/`）。同理，`sbrk` 的声明位置在后文提到的是 `lib/user/syscall.c`，
    而 `lib/user/stdlib.S` 提供的是 C 标准库层面的 `malloc` 一族；读代码时请以仓库中实际文件为准。

---

<!-- 原文页面：docs/sbrk/pages/ -->

## 页（Pages）

### 分配页（Allocating pages）

用 `threads/palloc.h` 中的下列函数在 Pintos 内核中分配与释放页。

```
void* palloc_get_page(enum palloc_flags);
void* palloc_get_multiple(enum palloc_flags, size_t page_cnt);
void palloc_free_page(void* page);
void palloc_free_multiple(void* pages, size_t page_cnt);
```

`palloc` 系列函数用一张位图（bitmap）来跟踪哪些页空闲、哪些页已分配。`flags` 参数是下列取值的位掩码。

```
enum palloc_flags {
  PAL_ASSERT = 001, /* 失败即 panic。 */
  PAL_ZERO = 002,   /* 把页内容清零。 */
  PAL_USER = 004    /* 用户页。 */
};
```

页的集合被划分成两个独立的**池**（pool）：用户池与内核池。内核池中的页用于内核内部（例如内核线程的栈），用户池中的页则用于映射进用户进程的虚拟地址空间。这样划分的目的是：即使用户程序把内存用光，内核也不会失败。`PAL_USER` 标志告诉 `palloc` 函数从用户池分配所请求的页；否则它就从内核池分配。**如果你打算把某个页映射进进程的虚拟地址空间，就应当用 `PAL_USER` 从用户池中分配它。**

### 把页映射进虚拟地址空间（Mapping a page into a virtual address space）

`struct thread` 的 `pagedir` 成员是指向该进程页表的指针。切换到某个进程时，Pintos 用 `pagedir_activate` 函数把页目录基址寄存器（`%cr3`）设为该进程的页表，从而开始用这张页表做地址翻译。注意整个内核内存在每个进程的虚拟地址空间中都映射在 `PHYS_BASE` 及其以上的地址处，所以只要你在访问内核内存，所有进程的页表都是可以互换使用的。出于这个原因，我们有时把 `PHYS_BASE` 及其以上的地址称为**内核虚拟地址**（kernel virtual address）。

内核虚拟地址对应的物理地址可以通过减去 `PHYS_BASE` 算出。原则上这不必成立，但 Pintos 就是这样建立它的页表的，所以这条规律成立。`vtop` 与 `ptov` 函数（在 `threads/vaddr.h` 中）是替你完成这种转换的辅助函数，不过本作业中我们并不期望你非得用它们。

给定一个在内核虚拟内存中分配到的页，可以通过调用 `pagedir_set_page` 把它映射进某个进程的虚拟地址空间；该函数会处理两级层次页表的遍历，并按需要分配叶子节点。`pagedir_set_page` 的两个参数分别是：该页应当被映射到的用户进程虚拟地址，以及要映射的页的内核虚拟地址。`pagedir_set_page` 会去查出物理页号，替你建立所需的页表项，**所以你应当传入内核虚拟地址而不是物理页号。** 一旦把页映射进进程的虚拟地址空间，你就不必操心释放它了；进程退出时，`process_exit` 函数会调用 `pagedir_destroy`，后者会对映射进该进程地址空间的所有页调用 `palloc_free_page`。如果你希望某个页在进程结束之后仍然保持已分配状态，就应当先用 `pagedir_clear_page` 把它从页表中移除。

注意你用 `palloc_get_page` 分配到的页可能此前被分配过又被释放过，因此可能残留上一次分配时的数据。如果它曾被映射进某个用户进程，那它可能残留着上一个用户程序的数据。为了正确地实施保护（protection），**你应当在把页映射进用户进程之前初始化它的内容。这通常是把页中所有字节置零**，只有在特殊情况下才让页中包含特定数据（例如把新代码装载进进程，或把某个页从磁盘换回来）。在任何情况下，都绝不能因为某个物理页帧（frame）被复用而让内核或其他进程使用的内存暴露给某个进程。

### 小结与示例（Summary and example）

总结一下，把一个新页映射进进程虚拟地址空间的步骤如下。

1. 用 `palloc_get_page` 并传入 `PAL_USER` 标志，从用户池分配该页。
2. 把该页内容清零：可以用 `memset`，也可以在分配时传入 `PAL_ZERO` 标志（例如 `palloc_get_page(PAL_ZERO | PAL_USER)`）。
3. 用 `pagedir_set_page` 把该页映射进进程的虚拟地址空间。
4. 该页会在进程退出、`pagedir_destroy` 被调用时被释放。或者，如果你希望该页在其他时刻被释放，可以用 `pagedir_clear_page` 把它从页表中移除，之后再调用 `palloc_free_page` 释放它。

一个简单的示例见 `process.c` 中的 `setup_stack` 与 `install_page` 函数。**我们强烈建议你在动手做本作业之前先复习这两个函数并理解这个简单示例。**

!!! example "译者注：一次「映射一个新页」的走查"
    ```
    目标            在用户虚拟地址 uaddr（页对齐）处放一页全新的、内容全零的页
    ↓ palloc        palloc_get_page(PAL_ZERO | PAL_USER)  →  得到内核虚拟地址 kva
                     （用户池、内容已清零，不会泄漏上一任使用者的数据）
    ↓ pagedir       pagedir_set_page(thread->pagedir, uaddr, kva, writable)
                     函数内部自己把 kva 换成物理页号，写进两级页表的叶子
    ↓ 使用          此后用户进程访问 uaddr 即可读写这页；中断上下文里访问 kva 也仍然有效
    ↓ 收尾          进程退出 → process_exit → pagedir_destroy → palloc_free_page(kva)
                     若要「留一页不随进程退出释放」，先 pagedir_clear_page 再自己 palloc_free_page
    ```

---

<!-- 原文页面：docs/sbrk/syscall-implementation/ -->

## 系统调用实现（Syscall implementation）

建议你先读一遍 `process.c` 中的 `start_process` 与 `load` 函数。想一想，为了支持前面几节概述的堆功能，你需要在这两处做哪些新的初始化工作。

### 进程内存（Process memory）

每个进程都有自己的虚拟地址空间。这个地址空间的一部分会通过地址翻译映射到物理内存。为了构建一个内存分配器，我们需要理解堆（heap）具体是如何组织的。下面我们描述一个**Linux** 进程中内存的布局，重点关注堆的结构。你需要在 Pintos 中用 `sbrk` 系统调用实现一个简化版的堆。

![进程虚拟内存布局](https://cs162.org/static/hw/hw-memory/assets/images/vm.png)

堆是一段在进程虚拟地址空间中连续的内存，它有三个边界：

- 堆的底部（bottom of the heap）。
- 堆的顶部，称为断点（break）。断点可以用 `brk` 和 `sbrk` 改变。断点标记已映射内存空间的末尾。断点之上是尚未被操作系统映射到物理地址的虚拟地址。**为简单起见，本作业你只需要在 Pintos 中实现 `sbrk`。你不必操心 `brk`。你应当把 `sbrk` 作为 Pintos 中的一个新系统调用来实现。**
- 堆的硬上限（hard limit），断点不能越过它。更多信息见[资源限制（Resource limits）](https://cs162.org/static/hw/hw-memory/docs/sbrk/additional-information/#resource-limits)。**为简单起见，本作业你不应当实现对堆大小的硬上限。**

在本作业中，你会在已映射区（mapped region）中分配内存块，并在需要扩展已映射区时相应地移动断点。

!!! example "译者注：堆的三个边界与已映射区的关系"
    ```
    高地址
      ┌─────────────────────────────┐  ← 硬上限（本作业不实现；break 不得越过）
      │      未映射（访问会出错）      │
      ├─────────────────────────────┤  ← break（段断点，随 sbrk 上下移动）
      │      已映射但可能未用          │     sbrk(+n) 让 break 上移，已映射区扩大
      ├─────────────────────────────┤  ← 堆的实际使用部分（分配器在这里切块）
      │      堆起始地址（装载后固定）    │  ← load 处理完最后一个可装载段之后的页对齐地址
      ├─────────────────────────────┤
      │  text / data / bss          │  ← 可执行文件的可装载段
      └─────────────────────────────┘
    低地址
    ```

### 向操作系统申请内存（Requesting memory from the operating system）

堆的已映射区最初大小为 0。要扩展已映射区，我们就必须操作断点的位置。做法是通过 `sbrk`，它声明在 `lib/user/syscall.c` 中：

```
void* sbrk(intptr_t increment);
```

你的任务是：在 `src/userprog/syscall.c` 中实现一个 `syscall_sbrk` 函数，从而实现 `sbrk` 系统调用；它把断点的位置增加 `increment` 个字节，并返回**先前**断点的地址（也就是说，如果 `increment` 为正，返回的就是新映射内存的起始地址）。你需要对 `src/lib/syscall-nr.h`、`src/lib/user/syscall.c` 以及 `src/userprog/syscall.c` 中的系统调用处理程序做相应的修改。要取得断点的当前位置，传入 `increment` 为 0。在 Linux 上运行 `man 2 sbrk` 可获得更多有用信息。

要实现 `syscall_sbrk` 函数，你需要为每个进程跟踪两个变量：堆的起始位置，以及段断点（堆的末尾）。它们应当保存在 `struct thread` 中。下面我们说明如何使用这两个变量。

#### 确定堆的起始位置（Determining the start of the heap）

你应当确保进程的堆位于（即虚拟地址高于）该进程的代码以及从可执行文件装载的其他数据之上。你应当在程序被装载时确定堆应当从哪个地址开始，此后在整个进程生命期内它都应保持不变。仔细看 `process.c` 中的 `load` 函数。对于可执行文件中的每一个可装载段（还记得 Homework 0 里的段吗？），`load` 都会按可执行文件中指定的读/写权限与虚拟地址，在进程的虚拟地址空间中分配页，并把可执行文件中的数据读入这些页。你应当根据这些段被装载到内存中的位置，来确定堆应当从哪个地址开始。

ELF 可执行文件格式保证可装载段在可执行文件中按虚拟地址升序列出。**因此，你应当把堆起址设为由 `load` 函数处理完的最后一个可装载段之后的某个虚拟地址。** 我们建议选择一个页对齐（page-aligned）的地址作为堆的起点。

要了解更多关于 ELF 的信息，读 `man 5 elf`。

#### 操作段断点（Manipulating the segment break）

段断点应当是堆末尾之后的第一个地址，所以你可以在装载进程之后把数据段断点初始化为堆的起始地址。你应当只在对 `sbrk` 系统调用的响应中移动它。**用户程序应当能够从堆的起始地址开始写数据，直到但不包括段断点。** 如果用户程序移动段断点以增大堆，你应当按需分配页并把它们映射进用户的虚拟地址空间。如果用户程序移动段断点以缩小堆，你应当按需释放不再包含堆的一部分的那些页。你只应在段断点跨越页边界时才需要分配或释放页。

内存只能以页为单位映射进虚拟地址空间。因此，如果段断点不是页对齐的，那么「系统断点之后、下一个页边界之前」的内存可以被进程访问，这是可以接受的。更多信息见[未映射区与无人区（Unmapped region and no man's land）](https://cs162.org/static/hw/hw-memory/docs/sbrk/additional-information/#unmapped-region-and-no-mans-land)。

为一个进程的堆分配额外的页可能会失败，例如用户内存池耗尽、`palloc_get_page` 失败的时候。如果 `sbrk` 失败，其净效果应当是：`sbrk` 返回 `(void*) -1`，且段断点与进程堆都不受影响。这种情况下你可能需要撤销此前已经做过的所有操作。

最后，真实操作系统可能会像栈增长那样**懒**地为 `sbrk` 分配页：`sbrk` 只移动段断点，直到用户程序真正访问其堆中的数据时才分配页。**为简单起见，不要求你实现这个优化。**

!!! example "译者注：`sbrk` 的语义走查（堆起点 0x0804a000，断点 0x0804a000）"
    ```
    sbrk(0)        → 返回 0x0804a000（旧断点）；断点不变，不分配页
    sbrk(100)      → 返回 0x0804a000（旧断点，即新内存起点）
                     0x0804a064 仍在同一页内 → 断点变为 0x0804a064，不需要分配页
    sbrk(4096)     → 返回 0x0804a064
                     断点跨过页边界 → 为 0x0804b000 这一页 palloc_get_page(PAL_ZERO | PAL_USER)
                     并 pagedir_set_page 映射；断点变为 0x0804b064
    sbrk(-4096)    → 返回 0x0804b064；断点回到 0x0804a064，跨出页边界 → 释放 0x0804b000 那页
    sbrk(巨量)     → palloc 失败 → 撤销已做的映射与断点改动，返回 (void*) -1
    ```
    注意「可访问区间」是 `[堆起点, 断点)`；而由于按页映射，`[断点, 页边界)` 这段「无人区」实际上也可读写，不会报错。

!!! question "译者注：实现前自检"
    1. 堆起点为什么必须在 `load` 处理完所有可装载段之后再定？如果取「最后一个段结束地址」而不是页对齐地址，会出现什么问题？
    2. `sbrk` 的返回值在 `increment` 为负、为零、为正时分别是哪一段区间？返回的是新断点还是旧断点？
    3. 当 `increment` 让断点跨越多页时，你需要一次分配多少页？用 `palloc_get_multiple` 还是循环 `palloc_get_page`？
    4. 分配中途失败时，如何保证「断点与堆都不受影响」？需要 undo 哪些动作（`pagedir_clear_page`、`palloc_free_page`、断点回滚）？

---

<!-- 原文页面：docs/sbrk/additional-information/ -->

## 附加信息（Additional information）

### 未映射区与无人区（Unmapped region and no man's land）

前面我们看到，断点标记已映射虚拟地址空间的末尾。按这个假定，访问断点之上的地址应当触发错误（「总线错误」或「段错误」）。

虚拟地址空间是以页为单位映射的（通常是 4096 字节的某个倍数）。调用 `sbrk` 时，操作系统必须为堆映射更多内存。为此，它会把物理内存中的整整一页映射到堆的已映射区。这样一来，断点就可能并不恰好落在页边界上。这种情况下，断点与页边界之间的内存是什么状态呢？事实是：这段内存是可访问的，尽管它在断点之上、理论上应当是未映射的。与这个问题相关的 bug 特别隐蔽，因为无论你读还是写这片「无人区」（no man's land），都不会发生任何错误。

![无人区示意图](https://cs162.org/static/hw/hw-memory/assets/images/nomansland.png)

### 资源限制（Resource limits）

在 Homework 0 中，你简要探索过 `getrlimit` 系统调用。在 Linux 这样的现代操作系统中，进程对其资源使用是有上限的。例如，栈与堆的最大大小分别由资源 `RLIMIT_STACK` 与 `RLIMIT_DATA` 的限制所决定（见 `man 2 getrlimit`）。这两种资源各有一个**硬限制**（hard limit）和一个**软限制**（soft limit）。进程可以提升自己的软限制；软限制的存在是为了在进程使用的资源超出预期时引发错误，从而尽早发现 bug（例如资源泄漏）。硬限制只能由超级用户（`root`）提升，它的存在是为了防止资源滥用。本作业中，不要给栈大小或堆大小设置上界。你不需要实现资源限制。

---

<!-- 原文页面：docs/library_functions/ -->

## 库函数（Library functions）

本页是库函数部分的索引，原文只包含下列目录条目（译文按同一顺序展开为后续章节）：

- [简介（Introduction）](https://cs162.org/static/hw/hw-memory/docs/library-functions/introduction/)
- [内存分配器（Memory allocator）](https://cs162.org/static/hw/hw-memory/docs/library-functions/memory-allocator/)

---

<!-- 原文页面：docs/library-functions/introduction/ -->

## 分配器简介（Introduction）

作业的这一部分，你要从零实现自己的内存分配器。

### 编译（Compilation）

要编译这一部分的代码：

```
cd ~/code/personal/hw-memory/mm_alloc
make
```

### 骨架代码（Skeleton）

这一部分的代码位于 `hw-memory` 目录下的 `mm_alloc` 子目录中。

你会在 `mm_alloc.c` 中看到一个简单的骨架。`mm_alloc.h` 定义了包含三个函数的接口：`mm_malloc`、`mm_free`、`mm_realloc`。你需要实现这些函数。**不要改动其中任何一个函数的头部！**

给定的 `mm_test.c` 会做一些基本检查（sanity check），但并不是穷尽的测试。我们建议你在本地测试时修改这个文件来写一些自己的测试。

### 背景（Background）

`malloc` 与 `sbrk` 的手册页（man page）是本作业极好的参考资料。**注意：你必须用 `sbrk` 来分配堆区域。你不允许调用标准的 `malloc` / `free` / `realloc` 函数。**

你可能会想回头参考[本作业的第一部分](https://cs162.org/static/hw/hw-memory/docs/sbrk/syscall-implementation/)，了解进程内存是如何工作的。在这一部分中，你将在堆的已映射区中分配内存块，并用 `sbrk` 系统调用相应地移动断点。堆的已映射区最初大小为 0。

#### 堆的数据结构（Heap data structure）

堆上的一个简单内存分配器可以用链表数据结构来实现。链表的元素就是堆上已分配的内存块。为了组织这些数据，每个已分配的内存块前面都会有一个包含元数据（metadata）的头（header）。

对每个块，我们包含以下元数据：

`prev`、`next`

> 指向描述相邻块的元数据的指针

`free`

> 描述该块是否空闲的布尔值

`size`

> 该内存块的分配大小

![空闲链表示意图](https://cs162.org/static/hw/hw-memory/assets/images/freelist.png)

你也可以考虑使用[柔性数组成员（flexible array member）](https://en.wikipedia.org/wiki/Flexible_array_member)来充当指向内存块的指针。

!!! example "译者注：块与元数据头的布局"
    ```
    ptr 是 mm_malloc 返回给用户的地址，必须指向「可用空间」的起点，而不是 header：

      ┌──────────────┬───────────────────────────────┐
      │  header       │  用户可用空间（size 字节）        │
      │ prev / next   │  ↑                            │
      │ free / size   │  ptr ─────────────────────────┘
      └──────────────┴───────────────────────────────┘

    相邻块之间的链表关系（双向链表，便于 free 时 O(1) 找到左右邻居做合并）：

      [header|block] ⇄ [header|block] ⇄ [header|block]
        prev/next        prev/next        prev/next
    ```
    由于用户拿到的 `ptr` 在 header 之后，`mm_free` 里需要从 `ptr` 反推出 header 地址（例如 `(header*)ptr - 1` 或做指针减法），
    这也解释了为什么对齐（alignment）很重要：header 的大小应当使 `ptr` 依然满足对齐要求。

---

<!-- 原文页面：docs/library-functions/memory-allocator/ -->

## 内存分配器（Memory allocator）

组织内存分配器的方式有很多种。在作业的这一部分，你将用上一节所述的内存块链表来实现一个内存分配器。这一节我们说明在这个方案中分配、释放与重新分配应当如何工作。要让你的实现通过，你需要修改 `mm_alloc.c`。

### 分配（Allocation）

```
void* mm_malloc(size_t size);
```

用户会传入所请求的分配大小 `size`。务必让返回的指针指向已分配空间的起始处，而不是你的元数据头。一种简单的寻找可用内存的算法叫做**首次适配**（first fit）。当你的内存分配器被调用去分配内存时，它会遍历自己的块，直到找到一个足够大的空闲内存块。

下面是一些需要注意的实现细节。

- 如果找不到足够大的空闲块，就用 `sbrk` 在堆上开辟更多空间。
- 如果你找到的第一个内存块大到除了容纳新分配的块之外还能再容纳另一个块，就把这个大块一分为二：一块存放新分配的块，另一块作为剩余的空闲块。
- 如果你找到的第一个内存块只是比你需要的稍大一点，但不够容纳一个新块（也就是说，它不足以存放一个新块的元数据），那你要意识到：新分配块的末尾会有一些未被使用的空间。
- 如果你无法分配所请求的新大小，返回 `NULL`。
- 如果请求大小为 0，返回 `NULL`。
- 出于评分考虑，请在返回指针之前**把你分配到的内存清零**。

!!! example "译者注：first fit 的分裂与剩余空间"
    ```
    请求 mm_malloc(100)（假设 header 16 字节、需要 100 字节可用空间，并向上对齐）

    遍历空闲块：
      [ header | size=64  ]  太小，跳过
      [ header | size=4096]  足够大
        ↓ 分裂
      [ header | size=112 用 ]  ← 返回它的 payload 起始地址 ptr
      [ header | size=4096-16-112 空闲 ]  ← 残块仍留在空闲链表里

    若命中的空闲块只是「稍大一点」，例如 size=104：
      [ header | size=104 用 ]  ← 不分裂（拆分后残块连 header 都放不下）
                                 末尾那 4 字节就浪费掉了，属于内部碎片
    ```

### 释放（Deallocation）

```
void mm_free(void* ptr);
```

当用户用完自己的内存时，会调用你的内存分配器来释放内存，并传入他们从 `mm_malloc` 得到的那个指针 `ptr`。注意，释放并不意味着你必须把内存还给操作系统；你只需要从现在起能够把那个块用于未来的分配即可。

下面是一些需要注意的实现细节。

- 由于你的分配过程会分裂块，你可能会遇到**碎片化**（fragmentation）问题：当你的块都变得太小、无法满足大的分配请求时，尽管你其实拥有足够大的一片空闲内存。要解决这个问题，你必须在释放某个块时，若它与其他空闲块相邻，就**合并**（coalesce）连续的空闲块。
- 如果传入的是 `NULL` 指针，你的释放函数应当什么都不做。

!!! example "译者注：合并（coalesce）的三种情形"
    ```
    1) 只与右邻空闲块相邻
       [ 已释放块 ] [ 空闲块 ]      →   [        一个更大的空闲块        ]

    2) 只与左邻空闲块相邻
       [ 空闲块 ] [ 已释放块 ]      →   [        一个更大的空闲块        ]

    3) 左右都是空闲块（最容易被漏掉的一种）
       [ 空闲块 ] [ 已释放块 ] [ 空闲块 ]  →  [        一个更大的空闲块        ]

    若两边都不是空闲块，就只把该块的 free 置为真，挂回空闲链表即可。
    ```

### 重新分配（Reallocation）

```
void* mm_realloc(void* ptr, size_t size);
```

重新分配应当把 `ptr` 处已分配的块调整到 `size` 大小。一个建议的实现是：先用 `mm_malloc` 分配一个指定大小的块，用 `memcpy` 把旧数据拷贝到新块，最后再调用 `mm_free(ptr)`。请确保你处理了下列边界情形。

- 如果你无法分配所请求的新大小，返回 `NULL`。此时不要修改原来的块。
- `mm_realloc(ptr, 0)` 等价于调用 `mm_free(ptr)` 并返回 `NULL`。
- `mm_realloc(NULL, n)` 等价于调用 `mm_malloc(n)`。
- `mm_realloc(NULL, 0)` 等价于调用 `mm_malloc(0)`，而它应当只返回 `NULL`。
- 请确保你处理了 `size` 小于原大小的情况。

!!! question "译者注：分配器自检问题"
    1. 你的 `mm_malloc` 在命中块刚好等于所需大小时会不会误分裂，从而产生一个「放不下 header」的残块？
    2. `mm_free` 只在 `ptr` 为 `NULL` 时什么都不做；那如果用户重复释放同一个块，会发生什么？你有防护吗？
    3. `mm_realloc` 在 `size` 小于原大小时，是缩小块、还是原样返回？两种做法分别会在什么测试里暴露问题？
    4. 你返回的 `ptr` 满足最严格对齐要求（如 `sizeof(max_align_t)` 或 8/16 字节）吗？header 大小是否破坏了这一对齐？
    5. 分配内存「清零」这一步，是放在 `mm_malloc` 里做，还是放在 `mm_realloc` 里也要做（新扩出来的部分）？

---

<!-- 原文页面：docs/submission/ -->

## 提交（Submission）

要提交并推送到自动评分器，把改动推送到你的仓库即可，这会触发自动评分器。几分钟内你应该会收到自动评分器发来的邮件。如果你在半小时内没有收到自动评分器的邮件，请通过 Ed 上的私密帖通知 staff。

你的代码不应包含多余的或调试用的打印语句，因为这会干扰自动评分器。

---

## 原文页面索引

1. [HW 4: Memory](https://cs162.org/static/hw/hw-memory/) — 主页（Introduction / Getting started）
2. [sbrk](https://cs162.org/static/hw/hw-memory/docs/sbrk/) — sbrk 部分索引
3. [Introduction（sbrk）](https://cs162.org/static/hw/hw-memory/docs/sbrk/introduction/) — 编译、骨架代码与相关文件
4. [Pages](https://cs162.org/static/hw/hw-memory/docs/sbrk/pages/) — `palloc`、`pagedir_set_page` 与映射示例
5. [Syscall implementation](https://cs162.org/static/hw/hw-memory/docs/sbrk/syscall-implementation/) — 进程内存、堆起点与段断点
6. [Additional information](https://cs162.org/static/hw/hw-memory/docs/sbrk/additional-information/) — 无人区与资源限制
7. [Library functions](https://cs162.org/static/hw/hw-memory/docs/library_functions/) — 库函数部分索引
8. [Introduction（Library functions）](https://cs162.org/static/hw/hw-memory/docs/library-functions/introduction/) — 编译、骨架、堆的数据结构
9. [Memory allocator](https://cs162.org/static/hw/hw-memory/docs/library-functions/memory-allocator/) — 分配、释放、重新分配
10. [Submission](https://cs162.org/static/hw/hw-memory/docs/submission/) — 提交与自动评分器
