---
title: "Computer System: A Programmer's Perspective"
---

!!! tip "CSAPP · Computer Systems: A Programmer's Perspective (3rd Edition)"
    *Bryant & O'Hallaron · 12 章正文 + 7 个核心实验（Arch / Perf 两个选做）*

    这门课的主线是**读一章、写一章、用一个实验验收**：每一块知识都配一个 lab，做不出来通常说明那一节还没读懂。
    自学者不需要 CMU 的 Autolab 账号——官方给每个实验都提供了 self-study handout，本地的 `btest` / `mdriver` / `tsh` 就能自评。

    官方材料：[教材主页](https://csapp.cs.cmu.edu/) ｜ [实验与 handout 下载](https://csapp.cs.cmu.edu/3e/labs.html) ｜ [学生站点（代码示例 / 勘误）](https://csapp.cs.cmu.edu/3e/students.html) ｜ [CMU 15-213 日程](https://www.cs.cmu.edu/~213/schedule.html)

!!! abstract "学完这门课能学会什么？"
    - [ ] 说清 `hello.c` 从源文件到进程的完整链路：预处理 → 编译 → 汇编 → 链接 → 加载 → 运行
    - [ ] 手算补码、无符号溢出、IEEE 754 编码与舍入，并用受限 C 实现位运算函数（Data Lab）
    - [ ] 读懂 `objdump -d` 的 x86-64 汇编：寻址、条件码、循环、switch、栈帧与过程调用
    - [ ] 用 gdb 逆向一个没有源码的二进制（Bomb Lab），并构造栈溢出与 ROP 攻击串（Attack Lab）
    - [ ] 描述 Y86-64 的顺序与流水线数据通路，说清数据冒险、控制冒险与转发
    - [ ] 用 CPE 和依赖链分析性能，写出循环展开、多累加器的代码，并知道何时被编译器与硬件限制
    - [ ] 由地址手算 tag / set / offset，写出 LRU 缓存模拟器并优化矩阵转置（Cache Lab）
    - [ ] 解释 ELF、符号解析、重定位、动态链接与 PIC，能用 `readelf` / `nm` 定位链接错误
    - [ ] 用 fork / exec / 信号 / 作业控制实现一个 shell（Shell Lab）
    - [ ] 手算多级页表地址翻译，解释缺页、TLB 与 mmap，并写出 malloc / free / realloc（Malloc Lab）
    - [ ] 用 socket 与线程写并发服务器，处理竞争、死锁与线程安全，完成并发缓存代理（Proxy Lab）
    - [ ] 把 12 章串成一条「数据 → 程序 → 性能 → 存储 → 系统」的主线，对着一页图讲 15 分钟

## 日程安排 {#schedule}

按 **10 周 / 70 天** 排，每个阶段的最后一天是验收日。天数是预算不是死线：一章读不完就顺延，但**别跳过验收**——那是后面实验的地基。

:::weeks
### 阶段 0 起步
Day 1-2 · 验收：跑通工具链，讲清 hello 的一生

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第1天 | <span class="schedule-chap">Ch.1</span> | 系统漫游：编译四步（预处理 / 编译 / 汇编 / 链接）· 存储层次与缓存的第一印象 · 操作系统三个抽象（进程 / 虚拟内存 / 文件）· 网络与并发初识 | 画一张 hello.c → 进程的流程图 |
| 第2天 | <span class="schedule-chap">工具链</span> | Linux / WSL / Docker 环境 · <code>gcc -E/-S/-c/-o</code> · <code>objdump -d</code> · gdb 断点 / 单步 / 查内存 · make 与 lab 的 <code>btest</code> | 用 <code>show_bytes</code> 验证本机字长与字节序 |
|||
### 阶段 1 数据表示
Day 3-9 · 验收：dlc 全绿 + 手算 IEEE 754

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第3天 | <span class="schedule-chap">Ch.2.1</span> | 信息存储：十六进制与进制转换 · 字长与地址 · 字节序 · 布尔代数与位运算 · 逻辑运算 · 移位 | 手算 8 道进制 / 字节序题 |
| 第4天 | <span class="schedule-chap">Ch.2.2</span> | 整数表示：无符号与补码 · 取值范围 · 有符号 / 无符号转换 · 符号扩展与截断 | 写出 8 位与 64 位的 TMin / TMax |
| 第5天 | <span class="schedule-chap">Ch.2.3</span> | 整数运算：无符号加法与溢出判断 · 补码加法 · 乘法 · 乘 / 除以 2 的幂 · 补码的非 | 推导 4 个溢出与截断例子 |
| 第6天 | <span class="schedule-chap">Ch.2.4</span> | 浮点数：IEEE 754 单 / 双精度 · 规格化与非规格化 · 舍入 · 特殊值 · int / float / double 转换 | 手算 0.1f 与 1e10 的位模式 |
| 第7天 | <span class="schedule-chap">Data Lab</span> | 环境与 <code>dlc</code> / <code>btest</code> · 位运算题：<code>bitXor</code> · <code>tmin</code> · <code>isTmax</code> · <code>allOddBits</code> · <code>negate</code> | dlc 通过位运算部分 |
| 第8天 | <span class="schedule-chap">Data Lab</span> | 整数与移位题：<code>isAsciiDigit</code> · <code>conditional</code> · <code>isLess</code> · <code>logicalShift</code> · <code>howManyBits</code> | btest 全绿（整数部分） |
| 第9天 | <span class="schedule-chap">Data Lab</span> | 浮点题：<code>floatScale2</code> · <code>floatFloat2Int</code> · <code>floatPower2</code> · 边界与特殊值调试 | dlc 零错误 · btest 全绿 <span class="schedule-badge badge-hard">实验</span> |
|||
### 阶段 2 机器级程序
Day 10-22 · 验收：Bomb 全拆 + Attack 通关

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第10天 | <span class="schedule-chap">Ch.3.1–3.3</span> | 历史视角 · 程序编码（<code>-S</code> / <code>-c</code> / objdump）· 数据格式（b / w / l / q 与 mov 后缀） | 对比 <code>-O0</code> 与 <code>-O1</code> 的同一函数 |
| 第11天 | <span class="schedule-chap">Ch.3.4</span> | 访问信息：16 个通用寄存器 · 操作数三种格式 · mov / movz / movs · push / pop · lea 的两种用法 | 默写寻址模式表 |
| 第12天 | <span class="schedule-chap">Ch.3.5</span> | 算术与逻辑：lea · inc / dec / neg / not · add / sub / imul · 移位 · 128 位乘除（cqto / idiv） | 每类指令配一个 C 例子并对照汇编 |
| 第13天 | <span class="schedule-chap">Ch.3.6</span> | 控制：条件码 · set / cmp / test · 跳转与条件转移 · 条件传送 cmov · do / while / for · switch 跳转表 | 把 for / while / switch 各反汇编一遍 |
| 第14天 | <span class="schedule-chap">Ch.3.7</span> | 过程：运行时栈 · call / ret · 参数传递（6 个寄存器 + 栈）· 调用者 / 被调用者保存 · 递归 | 手画递归 fib 的栈帧变化 |
| 第15天 | <span class="schedule-chap">Ch.3.8–3.9</span> | 数组（一维 / 多维 / 指针算术）· 结构体偏移与对齐 · 联合体 · 数据对齐规则 | 手算一个 struct 的大小与每个字段偏移 |
| 第16天 | <span class="schedule-chap">Bomb Lab</span> | gdb 工作流：<code>disas</code> · <code>x/s</code> · <code>x/i</code> · <code>info registers</code> · <code>break *addr</code> · phase_1 与 phase_2 | 拆掉 phase 1–2 |
| 第17天 | <span class="schedule-chap">Bomb Lab</span> | phase_3（switch 跳转表）· phase_4（递归）· 读懂输入校验逻辑 | 拆掉 phase 3–4 |
| 第18天 | <span class="schedule-chap">Bomb Lab</span> | phase_5（字符映射）· phase_6（链表 / 指针）· secret phase | 6 个 phase + secret 全拆 <span class="schedule-badge badge-hard">实验</span> |
| 第19天 | <span class="schedule-chap">Ch.3.10–3.11</span> | 指针与内存越界 · 缓冲区溢出与 gets · 栈随机化 / 栈保护 / 不可执行栈 · 浮点寄存器与 SSE 指令 | 讲清溢出如何改写返回地址 |
| 第20天 | <span class="schedule-chap">Attack Lab</span> | <code>hex2raw</code> · 代码注入 · Ctarget 的 touch1 / touch2 / touch3 · 栈帧中的返回地址与注入代码 | 通过 Ctarget 三个目标 |
| 第21天 | <span class="schedule-chap">Attack Lab</span> | ROP：gadget 搜索 · farm 与 gadget 链 · Rtarget 的 touch2 / touch3 · 对抗不可执行栈 | 通过 Rtarget 目标 <span class="schedule-badge badge-hard">实验</span> |
| 第22天 | <span class="schedule-chap">复盘</span> | 自己写 C → <code>-S</code> → objdump 对照 · 整理 x86-64 指令速查 · Ch.3 习题 | 一页 x86-64 速查表 |
|||
### 阶段 3 处理器架构
Day 23-27 · 验收：口述一条 addq 在流水线中的冒险

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第23天 | <span class="schedule-chap">Ch.4.1</span> | Y86-64 指令集 · 寄存器 / 指令编码 / 状态码 · CISC 与 RISC 的取舍 | 手写 5 条 Y86-64 指令的机器码 |
| 第24天 | <span class="schedule-chap">Ch.4.2–4.3</span> | HCL 布尔与字级逻辑 · SEQ 六阶段：取指 / 译码 / 执行 / 访存 / 写回 / 更新 PC | 画出 SEQ 的数据通路 |
| 第25天 | <span class="schedule-chap">Ch.4.4</span> | 流水线通用原理 · 吞吐与延迟 · 数据冒险 / 控制冒险 / 结构冒险 · 转发与暂停 | 手算 5 条指令的流水线图 |
| 第26天 | <span class="schedule-chap">Ch.4.5</span> | 流水线 Y86-64 · 转发优先级的 HCL · 分支预测 · 异常处理 | 标出每个冒险的解决位置 |
| 第27天 | <span class="schedule-chap">Arch Lab</span> | Y86-64 模拟器 · Part A：写 sum / rsum / copy · Part B / C：优化与流水线（选做） | 可跳过；做则 Part A 必过 |
|||
### 阶段 4 程序优化
Day 28-31 · 验收：把一段循环的 CPE 砍半

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第28天 | <span class="schedule-chap">Ch.5.1–5.6</span> | 编译器优化能力与限制 · CPE 度量 · 消除循环低效 · 减少过程调用 · 消除多余内存引用 | 对一个循环做三版优化并测 CPE |
| 第29天 | <span class="schedule-chap">Ch.5.7–5.8</span> | 超标量与乱序执行 · 功能单元与延迟 · 数据依赖与关键路径 · 循环展开 | 画出依赖图并找出关键路径 |
| 第30天 | <span class="schedule-chap">Ch.5.9–5.11</span> | 提高并行性 · 多累加器与重新结合 · 寄存器溢出 · 分支预测带来的限制 | 把同一内核的 CPE 再降一档 |
| 第31天 | <span class="schedule-chap">Ch.5.12–5.15</span> | 加载 / 存储单元与内存性能 · 真实世界的优化技巧 · 用 gprof / perf 定位瓶颈 · 小结 | 用 profiler 找出一处热点并改进 |
|||
### 阶段 5 存储层次
Day 32-37 · 验收：csim 正确 + 转置达标

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第32天 | <span class="schedule-chap">Ch.6.1–6.2</span> | SRAM / DRAM / 磁盘 / SSD · 总线与 I/O · 局部性：时间 / 空间 / 步长 | 对一个矩阵程序数 cache miss |
| 第33天 | <span class="schedule-chap">Ch.6.3–6.4</span> | 存储层次 · 缓存结构 · 直接映射 / 组相联 / 全相联 · 替换与写策略 · 地址切分 | 手算 tag / set / offset |
| 第34天 | <span class="schedule-chap">Ch.6.5–6.7</span> | 缓存友好代码 · 分块 · 缓存对程序性能的影响 · 小结 | 推导分块大小为什么取 √C |
| 第35天 | <span class="schedule-chap">Cache Lab</span> | Part A：<code>csim.c</code> · <code>-s -E -b -t</code> 参数 · LRU 与命中统计 · 读 valgrind trace | csim 正确解析并统计 |
| 第36天 | <span class="schedule-chap">Cache Lab</span> | Part B：32×32 与 64×64 转置 · 分块 + 局部变量 · 冲突 miss | 32×32 达到满分 |
| 第37天 | <span class="schedule-chap">Cache Lab</span> | Part B 续：64×64 的 8×8 分块与对角线处理 · 61×67 的暴力优化 | 三档全部达标 <span class="schedule-badge badge-hard">实验</span> |
|||
### 阶段 6 链接
Day 38-40 · 验收：解释一次 undefined reference

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第38天 | <span class="schedule-chap">Ch.7.1–7.6</span> | 编译器驱动 · 静态链接 · 可重定位目标文件 · ELF 段 · 符号表 · 符号解析（强符号 / 弱符号） | 用 <code>readelf -s</code> 读懂符号表 |
| 第39天 | <span class="schedule-chap">Ch.7.7–7.12</span> | 重定位 · 可执行文件 · 加载 · 共享库与动态链接 · PIC 与 GOT / PLT | 解释 <code>-fPIC</code> 为什么需要 GOT |
| 第40天 | <span class="schedule-chap">Ch.7.13–7.15</span> | 库打桩（链接时 / 加载时 / 运行时）· binutils 工具 · 小结 + 实战 | 复现符号冲突与 undefined reference |
|||
### 阶段 7 异常控制流
Day 41-47 · 验收：tsh 通过全部 trace

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第41天 | <span class="schedule-chap">Ch.8.1–8.3</span> | 异常（中断 / 陷阱 / 故障 / 终止）· 进程抽象 · 系统调用错误处理 | 用 <code>strace</code> 看一个程序的系统调用 |
| 第42天 | <span class="schedule-chap">Ch.8.4</span> | getpid / fork / wait / waitpid / execve / exit · fork 的输出与内存语义 · 运行程序 | 手算 5 个 fork 输出题 |
| 第43天 | <span class="schedule-chap">Ch.8.5</span> | 信号机制：术语 · 发送（kill / alarm / 硬件异常）· 接收与默认行为 · 阻塞与 pending · 进程组 | 画出信号的 pending / blocked 状态 |
| 第44天 | <span class="schedule-chap">Ch.8.5–8.7</span> | 写信号处理程序的规则 · 异步信号安全 · sigsuspend 与竞态 · 回收子进程 · setjmp / longjmp · 进程工具 | 讲清为什么 wait 要放在循环里 |
| 第45天 | <span class="schedule-chap">Shell Lab</span> | tsh 框架 · eval · 内置命令（quit / jobs / bg / fg）· 作业链表 | 通过 trace01–06 |
| 第46天 | <span class="schedule-chap">Shell Lab</span> | 进程组与前台进程 · SIGINT / SIGTSTP 转发 · SIGCHLD 回收 · 竞态调试 | 通过 trace07–13 |
| 第47天 | <span class="schedule-chap">Shell Lab</span> | 后台作业与 fg / bg 的边界 · 回收已停止进程 · 全量回归 | 全部 trace 通过 <span class="schedule-badge badge-hard">实验</span> |
|||
### 阶段 8 虚拟内存
Day 48-56 · 验收：mdriver 的 util / throughput 达标

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第48天 | <span class="schedule-chap">Ch.9.1–9.4</span> | 物理 / 虚拟地址 · 地址空间 · VM 作为缓存（页表 / 缺页）· VM 作为内存管理（共享 / 写时复制） | 画虚拟地址到物理地址的映射 |
| 第49天 | <span class="schedule-chap">Ch.9.5–9.6</span> | 保护位 · 地址翻译 · TLB · 多级页表 · 一次访问的端到端翻译流程 | 手算一次多级页表翻译 + TLB 命中 |
| 第50天 | <span class="schedule-chap">Ch.9.7–9.8</span> | Core i7 / Linux 内存系统 · 页表项格式 · mmap · fork / execve 与共享对象 · 用户级 mmap | 用 mmap 写一个读写文件的小程序 |
| 第51天 | <span class="schedule-chap">Ch.9.9</span> | malloc / free 语义 · 碎片 · 隐式空闲链表 · 边界标记 · 合并 | 手画 4 次 malloc / free 后的堆 |
| 第52天 | <span class="schedule-chap">Ch.9.9–9.12</span> | 显式空闲链表 · 分离空闲链表 · realloc 的实现 · 分配器设计取舍 · 垃圾回收与常见内存错误（略读） | 选一种结构并说出取舍 |
| 第53天 | <span class="schedule-chap">Malloc Lab</span> | Part 1：<code>mm.c</code> 框架 · <code>mm_init</code> / <code>mm_malloc</code> / <code>mm_free</code> · 隐式链表版 · mdriver 的 util / throughput | 通过正确性测试 |
| 第54天 | <span class="schedule-chap">Malloc Lab</span> | Part 2：<code>mm_realloc</code> · 指针错误调试 · 边界（对齐 / 最小块 / 合并） | 正确性全过 |
| 第55天 | <span class="schedule-chap">Malloc Lab</span> | Part 3：显式链表或分离适配 · 减少碎片 · 对比 util 与 throughput | util / throughput 接近目标 |
| 第56天 | <span class="schedule-chap">Malloc Lab</span> | Part 4：调优与回归 · 用 valgrind 复查 · 记录每轮分数 | 达到目标分数 <span class="schedule-badge badge-hard">实验</span> |
|||
### 阶段 9 I/O · 网络 · 并发
Day 57-68 · 验收：proxy 通过并发与缓存测试

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第57天 | <span class="schedule-chap">Ch.10</span> | Unix I/O · 文件与 inode · open / close / read / write · RIO 包 · 共享文件与重定向 · 标准 I/O | 用 RIO 写一个 cat |
| 第58天 | <span class="schedule-chap">Ch.11.1–11.3</span> | 客户端-服务器模型 · 网络与协议分层 · IP / 域名 / DNS · 套接字地址结构 | 用 getaddrinfo 解析一个域名 |
| 第59天 | <span class="schedule-chap">Ch.11.4</span> | socket / bind / listen / accept / connect · 字节序转换 · 一个 echo 服务器 | 跑通 echo 客户端 / 服务端 |
| 第60天 | <span class="schedule-chap">Ch.11.5–11.7</span> | HTTP 请求 / 响应 · Web 服务器结构 · Tiny 服务器逐行读 · 小结 | 讲清 Tiny 的并发模型 |
| 第61天 | <span class="schedule-chap">Ch.12.1–12.2</span> | 基于进程的并发 · 状态机 · I/O 多路复用（select / epoll）· 事件驱动服务器 | 写一个 select 版 echo |
| 第62天 | <span class="schedule-chap">Ch.12.3–12.4</span> | 线程（pthread_create / join）· 线程内存模型 · 共享变量与寄存器 | 用线程改写 echo |
| 第63天 | <span class="schedule-chap">Ch.12.5</span> | 信号量 · 互斥锁 · 生产者-消费者 · 读者-写者 · 用信号量调度线程 | 实现有界缓冲区 |
| 第64天 | <span class="schedule-chap">Ch.12.6–12.7</span> | 并行性 · 线程安全与可重入 · 竞争 · 死锁 · 小结 | 找出并修复一个竞争 |
| 第65天 | <span class="schedule-chap">Proxy Lab</span> | 代理框架 · HTTP 请求解析 · 转发与响应 · 顺序服务器 | 顺序代理跑通 |
| 第66天 | <span class="schedule-chap">Proxy Lab</span> | 并发：每连接一线程 / 预线程 · 文件描述符管理 · SIGPIPE | 通过并发测试 |
| 第67天 | <span class="schedule-chap">Proxy Lab</span> | 缓存：LRU · 读者-写者锁 · 缓存键与大小 · 线程安全 | 通过缓存测试 |
| 第68天 | <span class="schedule-chap">Proxy Lab</span> | 收尾：EOF / 错误处理 · 压力测试 · 复盘整体架构 | 全部测试通过 <span class="schedule-badge badge-hard">实验</span> |
|||
### 阶段 10 复盘
Day 69-70 · 验收：一页图讲 15 分钟

| 天 | 章节 | 学习内容与任务 | 产出 / 验收 |
| --- | --- | --- | --- |
| 第69天 | <span class="schedule-chap">复盘（一）</span> | Ch.2 / 3 / 4 / 5：数据 → 程序 → 硬件 → 性能；重做错题，补齐速查表 | 一页「程序如何跑起来」 |
| 第70天 | <span class="schedule-chap">🎉 完成</span> | Ch.6–12：存储 → 链接 → 进程 → 内存 → 系统；画一页知识图谱，口述 20 问 | 一页总图 · 庆祝！ |
:::

## 学习单元打卡 {#checkin}

一个「单元」≈ 2–4 天，等于上面一个阶段里的一块知识或一个实验，**不再按小节拆**。点 ❌ 即可标记完成，状态存在浏览器本地；折叠头会显示 `(已完成 / 总数)`。

```checklist
title: "阶段 0 · 起步"
icon: "🌱"
items:
  - text: "Ch.1 计算机系统漫游"
    icon: "📖"
    status: done
  - text: "工具链：gcc · objdump · gdb · make"
    icon: "🛠"
    status: todo
```
```checklist
title: "阶段 1 · 数据表示"
icon: "📚"
items:
  - text: "Ch.2.1–2.3 信息存储 · 整数表示 · 整数运算"
    icon: "📖"
    status: todo
  - text: "Ch.2.4–2.5 浮点数与 IEEE 754"
    icon: "📖"
    status: todo
  - text: "Data Lab：位运算 / 整数 / 浮点"
    icon: "🧪"
    status: todo
```
```checklist
title: "阶段 2 · 机器级程序"
icon: "📚"
items:
  - text: "Ch.3.1–3.5 汇编基础：编码 · 数据格式 · 访问 · 算术逻辑"
    icon: "📖"
    status: todo
  - text: "Ch.3.6 控制：条件码 · 跳转 · 循环 · switch"
    icon: "📖"
    status: todo
  - text: "Ch.3.7–3.9 过程调用 · 栈帧 · 数组与结构体"
    icon: "📖"
    status: todo
  - text: "Bomb Lab：6 个 phase + secret"
    icon: "🧪"
    status: todo
  - text: "Ch.3.10–3.11 缓冲区溢出 · 浮点代码"
    icon: "📖"
    status: todo
  - text: "Attack Lab：代码注入 + ROP"
    icon: "🧪"
    status: todo
```
```checklist
title: "阶段 3 · 处理器架构"
icon: "📚"
items:
  - text: "Ch.4.1–4.3 Y86-64 · HCL · 顺序实现"
    icon: "📖"
    status: todo
  - text: "Ch.4.4–4.5 流水线 · 冒险 · 转发"
    icon: "📖"
    status: todo
  - text: "Arch Lab（选做）：Y86-64 汇编与优化"
    icon: "🧪"
    status: todo
```
```checklist
title: "阶段 4 · 程序优化"
icon: "📚"
items:
  - text: "Ch.5.1–5.6 性能度量 · 消除低效"
    icon: "📖"
    status: todo
  - text: "Ch.5.7–5.11 现代处理器 · 循环展开 · 并行性"
    icon: "📖"
    status: todo
  - text: "Ch.5.12–5.15 内存性能 · 瓶颈定位"
    icon: "📖"
    status: todo
```
```checklist
title: "阶段 5 · 存储层次"
icon: "📚"
items:
  - text: "Ch.6.1–6.4 存储技术 · 局部性 · 缓存结构"
    icon: "📖"
    status: todo
  - text: "Ch.6.5–6.7 缓存友好代码 · 性能影响"
    icon: "📖"
    status: todo
  - text: "Cache Lab A：csim 缓存模拟器"
    icon: "🧪"
    status: todo
  - text: "Cache Lab B：矩阵转置优化"
    icon: "🧪"
    status: todo
```
```checklist
title: "阶段 6 · 链接"
icon: "📚"
items:
  - text: "Ch.7.1–7.7 目标文件 · ELF · 符号解析 · 重定位"
    icon: "📖"
    status: todo
  - text: "Ch.7.8–7.15 加载 · 动态链接 · PIC · 打桩"
    icon: "📖"
    status: todo
```
```checklist
title: "阶段 7 · 异常控制流"
icon: "📚"
items:
  - text: "Ch.8.1–8.4 异常 · 进程 · 进程控制"
    icon: "📖"
    status: todo
  - text: "Ch.8.5 信号"
    icon: "📖"
    status: todo
  - text: "Ch.8.6–8.8 非本地跳转 · 进程工具"
    icon: "📖"
    status: todo
  - text: "Shell Lab：作业控制 shell"
    icon: "🧪"
    status: todo
```
```checklist
title: "阶段 8 · 虚拟内存"
icon: "📚"
items:
  - text: "Ch.9.1–9.6 地址空间 · 页表 · 地址翻译"
    icon: "📖"
    status: todo
  - text: "Ch.9.7–9.8 案例 · 内存映射"
    icon: "📖"
    status: todo
  - text: "Ch.9.9 动态内存分配"
    icon: "📖"
    status: todo
  - text: "Ch.9.10–9.12 垃圾回收 · 常见内存错误"
    icon: "📖"
    status: todo
  - text: "Malloc Lab：malloc / free / realloc"
    icon: "🧪"
    status: todo
```
```checklist
title: "阶段 9 · I/O · 网络 · 并发"
icon: "📚"
items:
  - text: "Ch.10 系统级 I/O"
    icon: "📖"
    status: todo
  - text: "Ch.11.1–11.3 网络与 IP"
    icon: "📖"
    status: todo
  - text: "Ch.11.4–11.7 套接字 · HTTP · Tiny"
    icon: "📖"
    status: todo
  - text: "Ch.12.1–12.2 进程并发 · I/O 多路复用"
    icon: "📖"
    status: todo
  - text: "Ch.12.3–12.5 线程 · 共享变量 · 信号量"
    icon: "📖"
    status: todo
  - text: "Ch.12.6–12.7 并行 · 线程安全 · 死锁"
    icon: "📖"
    status: todo
  - text: "Proxy Lab：并发缓存代理"
    icon: "🧪"
    status: todo
```
```checklist
title: "阶段 10 · 复盘"
icon: "📝"
items:
  - text: "复盘（一）：Ch.2–5 数据 · 程序 · 性能"
    icon: "📝"
    status: todo
  - text: "复盘（二）：Ch.6–12 存储 · 系统 · 一页图"
    icon: "📝"
    status: todo
```
## 实验一览 {#labs}

| 实验 | 对应章节 | 难度 / 投入 | 写什么 | 材料 |
| --- | --- | --- | --- | --- |
| Data Lab | Ch.2 | ★★ · 2–3 天 | 用受限 C 实现位运算、补码与浮点函数 | <a href="https://csapp.cs.cmu.edu/3e/datalab.pdf">writeup</a> · <a href="https://csapp.cs.cmu.edu/3e/datalab-handout.tar">handout</a> |
| Bomb Lab | Ch.3.1–3.9 | ★★★ · 3 天 | gdb 逆向二进制，找出 6 个 phase 的输入 | <a href="https://csapp.cs.cmu.edu/3e/bomblab.pdf">writeup</a> · <a href="https://csapp.cs.cmu.edu/3e/bomb.tar">self-study bomb</a> |
| Attack Lab | Ch.3.10 | ★★★★ · 2–3 天 | 栈溢出代码注入 + 返回导向编程（ROP） | <a href="https://csapp.cs.cmu.edu/3e/attacklab.pdf">writeup</a> · <a href="https://csapp.cs.cmu.edu/3e/target1.tar">targets</a> |
| Arch Lab（选做） | Ch.4 | ★★★★ · 3–5 天 | 写 Y86-64 汇编，优化 ncopy，改流水线 | <a href="https://csapp.cs.cmu.edu/3e/archlab.pdf">writeup</a> · <a href="https://csapp.cs.cmu.edu/3e/archlab-handout.tar">handout</a> |
| Perf Lab（选做） | Ch.5 | ★★★ · 2–3 天 | 优化卷积 / 转置内核，压到目标 CPE | <a href="https://csapp.cs.cmu.edu/3e/perflab.pdf">writeup</a> · <a href="https://csapp.cs.cmu.edu/3e/perflab-handout.tar">handout</a> |
| Cache Lab | Ch.6 | ★★★★ · 3–4 天 | LRU 缓存模拟器 + 矩阵转置优化 | <a href="https://csapp.cs.cmu.edu/3e/cachelab.pdf">writeup</a> · <a href="https://csapp.cs.cmu.edu/3e/cachelab-handout.tar">handout</a> |
| Shell Lab | Ch.8 | ★★★★ · 3 天 | 带作业控制的 shell：fork / exec / 信号 | <a href="https://csapp.cs.cmu.edu/3e/shlab.pdf">writeup</a> · <a href="https://csapp.cs.cmu.edu/3e/shlab-handout.tar">handout</a> |
| Malloc Lab | Ch.9.9 | ★★★★★ · 4–5 天 | 实现 malloc / free / realloc 并调优 | <a href="https://csapp.cs.cmu.edu/3e/malloclab.pdf">writeup</a> · <a href="https://csapp.cs.cmu.edu/3e/malloclab-handout.tar">handout</a> |
| Proxy Lab | Ch.10–12 | ★★★★★ · 4–5 天 | 并发 + 缓存的 HTTP 代理 | <a href="https://csapp.cs.cmu.edu/3e/proxylab.pdf">writeup</a> · <a href="https://csapp.cs.cmu.edu/3e/proxylab-handout.tar">handout</a> |

## 参考资源 {#resources}

- **教材**：Bryant & O'Hallaron, *Computer Systems: A Programmer's Perspective*, 3rd Ed.；中文版《深入理解计算机系统》（第 3 版）。3e 以 x86-64 为主线，实验也全部改为 64 位，尽量用 3e。
- **官方**：[教材主页](https://csapp.cs.cmu.edu/) · [3e 学生站点](https://csapp.cs.cmu.edu/3e/students.html)（代码示例、勘误、handout） · [实验页](https://csapp.cs.cmu.edu/3e/labs.html)
- **课程**：[CMU 15-213 日程](https://www.cs.cmu.edu/~213/schedule.html)，与本书同源，可按讲次对照阅读顺序。
- **工具**：`gcc` / `objdump` / `readelf` / `nm` / `gdb` / `valgrind` / `perf`。实验一律在 64 位 Linux 上做（WSL2、Docker 或虚拟机均可）。
