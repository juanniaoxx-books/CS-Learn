:::intro 
**原书** 第4, 5, 6章

进程（Process）是操作系统对一个“正在运行的程序实例”的抽象。 简单说：程序是硬盘上的静态文件，进程是程序被加载到内存并运行起来后的动态实体
:::
### 进程 与 进程 API 

!!! note "进程的生命周期"
    由于进程是对 **正在运行的程序实例** 的抽象, 是一个动态的概念. 所以想要完全理解进程也需要在动态的环境中, 即一个进程总是处于某种状态（运行 / 就绪 / 阻塞…）并在这些状态之间不断迁移, 而它当前处于什么状态由内核记录在 PCB 里.

    ![alt text](./images/进程状态转化图.png)
 
从上图我们可以发现一个**进程**的创建是从另一个进程 **fork()** 而来, 那么在深入创建的细节之前, 不妨思考一个问题? 那个最初的 **0号进程** 从何而来? 

!!! note "0号进程"
    在内核代码中, `init_task` 的 `task_struct(进程描述符)`, 内核栈 `init_stack` 以及内存描述符 `init_mm` 都是内核程序员预先定义好的 **静态变量**

    内核从`start_kernel()`开始执行, 接收并初始化那个已经存在的 `init_task` 使其成为第一个可供使用的运行实体. 

    0号进程运行在内核态, 没有用户空间, 并通过`kernel_thread()`产生1号进程与2号进程.

    1号进程是系统的第一个用户态进程, 也是所有用户空间进程的祖宗进程. 

    2号进程是系统所有内核线程(进程)的祖先, 负责创建和管理内核中其他所有后台进程. 


:::columns
![](./images/fork().svg)
|||
```cpp 
// 用于创建一个新的进程(父进程的内存以写时复制的方式交给子进程)
pid_t fork(void);
// 等待子进程结束, 并取回它的退出状态(需要 <sys/wait.h>)
pid_t waitpid(pid_t pid, int *wstatus, int options);
// 更简单的等待: 等待任意一个子进程
pid_t wait(int *wstatus);
// 用于在子进程中加载并执行新的程序
int execve(const char *pathname, 
            char *const argv[], 
            char *const envp[]);
// 终止进程
void exit(int status);
```
:::

!!! note "fork()" 
    对于`fork`和其名字一样, 是将父进程复制一份从而诞生新的子进程. 这两个进程执行的是相同的程序文本，但它们拥有栈、数据、堆段的各自副本, 子进程的栈、数据、堆段**逻辑上**是对父进程内存中相应部分的精确复制。注意这是逻辑视角：现代 Linux 用**写时复制(COW)**实现, `fork` 返回时两者共享同一批物理页并标记为只读, 谁先写谁触发缺页、内核才复制那一页。

    并且`fork()`函数最神奇地方在于对于父/子进程其返回值的不同, 若创建子进程成功fork()在父进程中返回子进程的PID, 若失败则返回-1; 而在子进程中返回0;

    ```cpp 
    // fork()的惯用用法
    pid_t childPid;             /* fork() 成功后，父进程用它记录子进程的 PID */
    switch (childPid = fork()) {
    case -1:                    /* fork() 失败 */
        /* 处理错误 */
        break;

    case 0:                     /* fork() 成功时子进程来到此处 */
        /* 执行子进程特有的操作 */
        break;

    default:                    /* fork() 成功时父进程来到此处 */
        /* 执行父进程特有的操作 */
        break;
    }
    ```

    如果不加限制的使用fork()会进入 [[竞争条件|fork()之后接下来被调度使用CPU的是这两个进程中的哪一个是不确定的]]

进程通过**PID**来区分,系统内核中使用**进程控制块(PCB)**用于管理和跟踪进程的数据结构. 所谓创建进程/销毁进程都是操作其PCB. 

```cpp 
// 在Linux中PCB被称为 task_struct,其包含数百个字段, 下面为极度精简版示意
struct task_struct {
    // 1. 状态与标识
    volatile long state;          // 进程状态
    pid_t pid;                    // 进程 ID
    struct task_struct *parent;   // 指向父进程 
    struct list_head children;    // 子进程链表 
    
    // 2. 调度信息
    int prio;                     // 动态优先级
    struct sched_entity se;       // 调度实体（包含 vruntime 等，CFS 调度器使用）

    // 3. 内存管理
    struct mm_struct *mm;         // 内存描述符指针 (fork 时复制，execve 时重建)
    struct mm_struct *active_mm;

    // 4. 文件系统与 I/O
    struct fs_struct *fs;         // 文件系统信息（当前工作目录、根目录）
    struct files_struct *files;   // 打开的文件描述符表 (file descriptor table)

    // 5. 上下文与硬件
    struct thread_struct thread;  // CPU 上下文切换时保存的硬件寄存器状态

    // 6. 退出与信号
    int exit_code;                // 退出码 (exit() 传入的参数)
    int exit_signal;              // 退出时向父进程发送的信号 (通常是 SIGCHLD)
    struct list_head sibling;     // 兄弟进程链表
    // ... 还有信号处理、定时器、命名空间等数百个字段
};
```

!!! warning "僵尸进程与孤儿进程"
    **僵尸进程(zombie)** 子进程已经调用 `exit()` 退出, 但父进程还没有用 `wait()` 回收, 于是内核只留下它的一小份 PCB（退出状态、统计信息），其余资源早已释放。滞留的僵尸不占内存页, 但占 PID 和内核表项。

    **孤儿进程(orphan)** 是父进程先退出、而它自己还在运行的进程, 一旦父进程没了, 它们会被 `init(PID 1)`（或最近的 subreaper）收养。

    两者不会互相转化——僵尸已经死了, 谈不上"变成孤儿"。如果僵尸的父进程先退出, 内核会把这个僵尸重新挂到 `init` 名下并**立即**回收掉。所以"父进程卡死"的后果是**僵尸一直不被回收**, 而不是它会变成孤儿。

### 受限直接运行(Limited Direct Execution)
:::columns
**用户态(user mode)**

- 执行非特权指令
- 访问用户空间
- 通常禁止控制硬件设备
|||
**内核态(Kernel mode)**

- 执行所有指令
- 可以访问内核空间与用户空间
- 可以直接控制硬件设备
:::

需要注意的是内核态与用户态是软硬件协同的结果, 而二者发生转换的情况大体上有三种. **系统调用(system call)**, **中断(Interrupt)**, **异常(Exception)**.

!!! note "系统调用(system call)"
    系统调用（system call）是进入内核的一个受控入口，它允许进程请求内核代表该进程执行某项动作, 内核通过系统调用的API向程序提供服务.

    对于应用程序员来说, 系统调用的使用(调用)和调用一个普通函数其实并没有多大区别. 例如上面创建进程的 `fork()`, 它对外提供的 API 接口和调用一个普通的 C 函数的过程完全一致. 但如果深究的话, 底层还是有许多有趣的事情发生.


```diagram-player
demo: syscall-flow
```

!!! tip "系统调用一图流"
    ![](./images/系统调用一图流.svg)


!!! note "定时器中断"
    由可编程硬件定时器周期性产生的**(硬件)中断**。用于实现抢占式调度和系统时间维护. 当硬件的定时器时间片耗尽, 向CPU发出中断请求. 从而将CPU控制权让渡给操作系统内核从而避免出现某一个应用进程长期占有CPU,并让操作系统内核能定期检查是否有需要自己处理的任务. 


![](./images/时钟中断.svg)



### 相关资源

[进程创建的细节-fork() TLPI](https://juanniaoxx-books.github.io/Linux-UNIX-/chapters/ch24/)

[进程控制 APUN](https://juanniaoxx-books.github.io/APUN-Chinese/chapters/ch08/)

[系统调用 TLPIc3.1](https://juanniaoxx-books.github.io/Linux-UNIX-/chapters/ch03/)
