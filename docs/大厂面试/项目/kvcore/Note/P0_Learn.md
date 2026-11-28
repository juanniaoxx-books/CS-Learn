# 从P0中能学会什么

按照古法编程的角度其实拿到一个项目的第一步应该是`安装对应环境`,并且众所周知装环境是一个老大难问题
但得益于AI,现在只需要把项目文件丢进Agent并且问一句"帮我安装一下该项目的环境"就可以玩一会手机了.
所以我们跳过这一步.

## 从读`Main`函数开始

无论如何想尝试运行一下项目吧

```bash
# 终端A - 服务器
./scripts/linux_dev.sh run --host 0.0.0.0 --port 6380

# 终端B - 客户端
docker exec -it kvcore-dev bash
```
!!! tips "永远别忘记gdb"
    当执行完上述命令后,大概率是比较懵的不知道程序运行正确与否.然后我通过读P0的指导,发现上来就要求我们去读
    `eventloop.cpp`这个文件,就比较突兀。为什么要去读呢？这个时候突然想起来跟踪函数调用,看一下这服务器进程在干嘛就好了.

    ```bash
    gdb -p $(pgrep kvcore-server) -batch -ex "bt" 
    ```

    - 临时附加到 kvcore-server 进程并打印当前线程的调用栈，然后自动退出
    - `-p` attach 到指定 PID 的正在运行的进程
        - `PID` (Process ID) 用于唯一标识系统中的每一个进程
    - `$(pgrep kvcore-server)` 执行 pgrep kvcore-server，得到进程名匹配 kvcore-server 的 PID，并填入命令行
    - `-batch` 批处理模式,执行完命令直接退出而不进入交互界面
    - `-ex "bt"` 执行`bt`即`backtrace`打印当前函数(main)调用栈

执行上述`gdb`命令后,可以看到如下信息

```bash
root@3e6bd9f8fc82:/src# gdb -p $(pgrep kvcore-server) -batch -ex "bt"
[Thread debugging using libthread_db enabled]
Using host libthread_db library "/lib/aarch64-linux-gnu/libthread_db.so.1".
0x0000fe6bae5ebe20 in epoll_pwait () from /lib/aarch64-linux-gnu/libc.so.6
#0  0x0000fe6bae5ebe20 in epoll_pwait () from /lib/aarch64-linux-gnu/libc.so.6
#1  0x0000ca081e3e2910 in kvcore::net::EventLoop::poll_once (this=this@entry=0xfffff1266da8, timeout_ms=timeout_ms@entry=-1) at /src/src/core/net/event_loop.cpp:82
#2  0x0000ca081e3e2b64 in kvcore::net::EventLoop::run (this=this@entry=0xfffff1266da8) at /src/src/core/net/event_loop.cpp:62
#3  0x0000ca081e3e1ed4 in kvcore::Server::run (this=this@entry=0xfffff1266d30) at /src/src/server/server.cpp:30
#4  0x0000ca081e3e1754 in main (argc=5, argv=<optimized out>) at /src/src/server/main.cpp:46
[Inferior 1 (process 6428) detached]
```

![images](./images/P0-1.svg)

会发现进程停在了`epoll_pwait()`函数这里,所以去看一下这个函数，根据gdb我们会发现它在`event_loop.cpp`
这不就和要求对应上了吗？ 

```cpp
const int n = ::epoll_wait(epoll_fd_, events, kMaxEvents, static_cast<int>(timeout_ms));
```

Google一下发现`epoll_wait()`函数是e是Linux下`epoll I/O`多路复用机制中的核心系统调用,那么什么是`epoll`呢?

### epoll

!!! note "epoll"
    [深入理解epoll模型(特别详细)](https://zhuanlan.zhihu.com/p/427512269)
    === "epoll简介"
        **什么是 epoll？**

        `epoll` 是 Linux 内核提供的一种 **I/O 多路复用（I/O Multiplexing）** 机制。它是为了解决传统 `select` 和 `poll` 在处理海量文件描述符（FD）时性能急剧下降的问题而诞生的。可以简单理解为 `select/poll` 的增强升级版，是目前 Linux 下实现高并发网络编程（如 Nginx、Redis、Netty 等）的基石。

        ---

        **为什么需要 epoll？（传统方案的痛点）**

        在 `epoll` 出现之前，我们通常使用 `select` 或 `poll`，但它们存在致命的性能瓶颈：
        
        1. **并发上限低**：`select` 基于位图（BitMap）实现，受限于 `FD_SETSIZE` 宏（通常为 1024），无法处理上万级别的并发连接。
        
        2. **O(N) 的线性轮询** [^1]：每次调用，内核都需要遍历检查所有传入的 FD，当连接数很大时，大部分 FD 是空闲的，造成大量的 CPU 浪费。
        
        3. **频繁的数据拷贝**：每次调用 `select`，都需要将整个 `fd_set` 从用户态拷贝到内核态，返回时再拷贝回用户态，开销极大。

        ---

        **epoll 的核心优势**

        `epoll` 通过底层数据结构的重构，完美解决了上述痛点：

        1.  **没有最大并发限制**：`epoll` 支持的文件描述符数量上限是系统中可打开文件的最大数量（通常为数十万），不受 1024 的限制。
        
        2.  **极致的检索效率（O(1)）** [^2]：不再像 `select` 那样遍历所有连接。`epoll` 只会“告诉”你哪些 Socket 已经就绪，随着并发连接数增加，性能不降级（前提是活跃连接数有限）。
        
        3.  **避免内核态与用户态的内存拷贝**：`epoll` 通过 `mmap` 将内核的一块空间与用户空间共享，减少了不必要的数据拷贝。

        ---

        **epoll 的三大核心 API**

        使用 `epoll` 通常只需操作以下三个系统调用：
        
        1. **`epoll_create(int size)`**：创建一个 `epoll` 实例，返回一个文件描述符（epfd）。内核会在底层为其创建**红黑树**（用于管理所有注册的 FD）和**就绪链表**。
        2. **`epoll_ctl(int epfd, int op, int fd, struct epoll_event *event)`**：向 `epoll` 实例中添加、修改或删除需要监听的文件描述符和事件。底层操作的是红黑树，增删查改效率为 `O(log N)`。
        3. **`epoll_wait(int epfd, struct epoll_event *events, int maxevents, int timeout)`**：等待事件就绪。此时内核只需检查**就绪链表**，如果有数据就直接返回，否则挂起当前进程，直到超时或有新事件产生。

        ---

        **两种触发模式（重点）**

        `epoll` 支持两种事件触发机制，这是高并发编程中必须掌握的概念：
        
        1. **LT（Level Triggered，水平触发）**：**默认模式**。只要文件描述符上还有数据没读完，`epoll_wait` 就会一直通知你。逻辑简单，不易漏数据。
        2. **ET（Edge Triggered，边缘触发）**：**高速模式**。只有当数据从无到有（状态改变）的瞬间，才会通知你一次。使用 ET 模式时，**必须搭配非阻塞 I/O**，且一次性把数据读干净（读到返回 `EAGAIN` 为止），否则可能会导致数据残留且永远不再被唤醒。

        !!! tip "一句话总结"
            `epoll` 本质上是一个 **“事件驱动（Event-Driven）”** 的机制。你把关心的连接交给它（注册到红黑树），然后就可以去“睡觉”了。当底层的网卡接收到数据时，内核会通过中断和回调机制，把有数据的连接悄悄放进“就绪链表”中，并唤醒你（`epoll_wait`），你只需要处理这些活跃的连接即可.
    === "epoll和select的流程图"
        ![select](./images/P0-2-Select.svg)
        ![epoll](./images/P0-3-epoll.svg)
    === "一个简单的例子"
        ```cpp
        #include <sys/epoll.h>
        #include <unistd.h>
        #include <cstdio>
        int main() {
        // ① 建表：返回这张"登记表"的编号（一个 fd）
        const int efd = ::epoll_create1(EPOLL_CLOEXEC);
        // 造一根管子：p[0] 读端，p[1] 写端。
        // 用 pipe 代替 socket，是为了让例子跟网络无关。
        int p[2];
        if (::pipe(p) != 0) return 1;
        // ② 登记："p[0] 一旦可读，就把我弄醒"
        epoll_event ev{};
        ev.events = EPOLLIN;   // 我关心的是"可读"
        ev.data.fd = p[0];     // 到时候告诉我这是哪个 fd
        if (::epoll_ctl(efd, EPOLL_CTL_ADD, p[0], &ev) != 0) return 1;
        std::printf("登记完成：关注 fd=%d\n", p[0]);
        // ③ 睡觉：最多睡 1000ms。此时 CPU = 0，内核在替我们盯。
        epoll_event out[4]{};              // 内核把"谁有事"写进这个数组
        int n = ::epoll_wait(efd, out, 4, 1000);
        std::printf("第1次 wait：返回 %d\n", n);
        // 制造一个事件：往管子写 1 字节
        const char msg = 'A';
        (void)!::write(p[1], &msg, 1);
        std::printf("往管子写了 1 字节\n");
        // ④ 被叫醒：返回值 = 几个 fd 就绪；out[0] = 第一个就绪的 fd
        n = ::epoll_wait(efd, out, 4, 1000);
        std::printf("第2次 wait：返回 %d，被叫醒的是 fd=%d（events=0x%x）\n",
                    n, out[0].data.fd, static_cast<unsigned>(out[0].events));
        // ⑤ epoll 只负责"叫你"，不负责"搬数据"。数据要你自己 read。
        char buf[8]{};
        const ssize_t r = ::read(p[0], buf, sizeof(buf));
        std::printf("把数据读出来：%zd 字节，内容是 '%c'\n", r, buf[0]);
        return 0;
        }
        ```

[^1]: 基于底层的链表结构
[^2]: 基于底层的红黑树结构