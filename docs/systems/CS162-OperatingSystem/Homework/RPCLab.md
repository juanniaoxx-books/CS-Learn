---
title: "RPC Lab（rpcgen 协议规范、stub 与 KV Store）"
---

# RPC Lab

!!! info "原文与说明"
    本文是 [CS 162 RPC Lab](https://cs162.org/static/hw/lab-rpc/) 的中文翻译。
    原文由 RPC Lab 主页与 Protocol specification / RPC implementation / Issuing RPCs / KV store
    共 5 个页面组成，此处按官方侧边栏顺序合并为一篇，逐页对应。
    代码、命令、函数名、结构体名、协议字段与文件名保持原样；原文中的站内相对链接已补全为
    `https://cs162.org/static/hw/lab-rpc/...` 下的绝对地址。如与英文原文有出入，以英文原文为准。
    原文版权归 CS 162 staff 所有。

!!! abstract "这个实验要做什么"
    - 认识**远程过程调用（Remote Procedure Call, RPC）**：它如何把跨机器的通信包装成普通的函数调用，以及为什么需要**序列化（serialization）**。
    - 安装并启动 `rpcbind`，用 `rpcgen` 从 `.x` 协议文件自动生成客户端与服务端的桩代码（stubs）。
    - 在 `kv_store.x` 里用 **XDR 规范语言**新增 `ECHO`、`PUT`、`GET` 三个 RPC，并为每个 RPC 分配唯一的编号。
    - 在 `server.c` 里实现服务端 stub（`echo_1_svc`、`put_1_svc`、`get_1_svc`），在 `kv_store_client.c` 里实现客户端调用（`echo`、`put`、`get`）。
    - 用 `GHashTable` + `GBytes` 在服务端做一个真正的键值存储，最后用 `./bin/client` 的三个子命令做端到端验证。
    - 验收方式：`ECHO`、`PUT`、`GET` 都实现正确，就能在自动评分器（autograder）上拿满分。

!!! warning "开始前请记住"
    - 本实验**只能**修改三个文件：`kv_store.x`、`server.c`、`kv_store_client.c`。
    - 每次重启 Docker 工作区之后，都**必须**重新运行一次 `sudo service rpcbind start`，否则 `rpcbind` 调用起不来。
    - 服务端 stub 里的返回指针必须指向 **static** 变量（或者由你 `malloc` 并在下次调用时 `free`）——函数返回后栈上的变量就失效了。
    - `put_1_svc` 必须返回一个**有效指针**；由于 `rpcgen` 内部的一些古怪实现，返回 NULL 可能让你的程序挂住。
    - 客户端必须**真的向服务器发起 RPC**，不能只在本地把输入原样返回，否则过不了自动评分器的测试。

<!-- 原文页面：./ -->
## 概述（Introduction）

分布式系统中的机器之间必须互相通信。其中一种做法是使用远程过程调用（Remote Procedure Calls, RPC），它让机器之间的通信看起来就像普通的函数调用。实际上，RPC 把原始消息传递所需的底层序列化（serialization）抽象掉了，从而允许下面这样的交互：

- 客户端调用 `remoteFileSystem->Read("rutabaga")`。
- 底层的 RPC 库把这次函数调用序列化成请求，并发送给服务器。
- RPC 库在服务器端反序列化该请求，执行 `fileSys->Read("rutabaga")`，它返回一个响应。
- RPC 库把响应序列化，发送给客户端，再反序列化，把这次函数调用的返回值交给客户端。

实际上，这让客户端可以在一台完全不同的机器上调用函数，就像调用任何其他函数一样。

!!! note "序列化（Serialization）"
    序列化（serialization）是把结构体转换成可以经由 TCP 之类通信协议发送的字节的过程；反序列化（deserialization）则从序列化后的字节中恢复出原来的结构体。序列化格式规定了序列化与反序列化应当如何进行，并让相互通信的进程能够理解彼此收到的字节。例如，JSON 与 YAML 就是两种常见的序列化格式，它们常用于配置文件。

在本实验中，你将熟悉 [`rpcgen`](https://www.ibm.com/docs/en/aix/7.2?topic=call-rpcgen-protocol-compiler)——一个帮助你用 C 编写 RPC 应用的协议编译器（protocol compiler）。你将通过实现一个非常基础的键值（key/value, KV）存储来做到这一点：它允许客户端把键放进服务器端的哈希表（hash map），之后再通过向服务器发请求把它们读出来。

关于 `rpcgen` 的工作原理，请阅读[这份指南](https://docs.oracle.com/cd/E19683-01/816-1435/rpcgenpguide-21470/index.html)。不过，即将到来的 MapReduce 作业所需的全部相关内容，我们都会在本实验中覆盖。

### 准备（Getting started）

开始之前，先登录你的开发环境（development environment）并获取起始代码（starter code）。

```
cd ~/code/personal
git pull staff main
cd lab-rpc
```

你需要安装 `rpcbind`：

```
sudo apt-get install rpcbind
```

### 使用（Usage）

安装好 `rpcbind` 之后，你需要运行 `sudo service rpcbind start`，这会让 Docker 工作区能够开始处理 `rpcbind` 调用。**每次重启你的 Docker 工作区，你都需要重新运行一次这条命令。**

要编译代码，运行 `make`。它会用 `rpcgen` 生成所需的桩代码（stubs），并在 `bin/` 目录下生成 `server` 与 `client` 两个二进制。要测试这两个二进制，按下面的步骤操作：

1. 在作业的根目录下运行 `./bin/server`，以不带任何参数的方式启动 `server` 二进制。
2. 在另一个终端里，用相应的子命令运行客户端：

    ```
      client subcommands:
           example Make an EXAMPLE RPC
           echo    Make an ECHO RPC
           put     Make a PUT RPC
           get     Make a GET RPC
    ```

    目前只实现了 EXAMPLE RPC（它只是把输入加 1），但你将要实现的所有 RPC 的用法细节都列在下面：

    ```
     client example [INPUT]
     client echo [MSG]
     client put [KEY] [VALUE]
     client get [KEY]
    ```

    现在你可以试着运行 `./bin/client example 1`。你应当看到输出 `2`。

!!! tip "用一个 tmux 会话就够了"
    我们强烈建议使用 [`tmux`](https://github.com/tmux/tmux/wiki) 把单个终端复用成多个窗格，而不是为客户端和服务器分别开终端。

<!-- 原文页面：docs/protocol-specification/ -->
## 协议规范（Protocol specification）

开始之前，你要修改一份已有的协议规范（protocol specification），以定义一个新的远程过程（remote procedure）。

### 背景（Background）

为了能把 RPC 请求从客户端发到服务器，我们需要规定如何序列化与反序列化客户端的请求与服务端的回复。

`rpcgen` 让这件事变得更简单：它接收用 [XDR 规范语言（XDR specification language）](https://docs.oracle.com/cd/E19683-01/816-1435/6m7rrfn9f/index.html) 定义的消息协议，并自动生成所需的桩代码。

让我们看看当前的协议规范，它位于 `kv_store.x` 中。如你所见，XDR 语法与 C 非常相似，但要记住它们是两种不同的语言（所以文件扩展名是 `.x`）。凡是与本实验相关的差异，我们都会指出来。

```
 program KVSTORE {
	version KVSTORE_V1 {
		int EXAMPLE(int) = 1;
	} = 1;
} = 0x20000001;
```

!!! note "逐项拆解这份 XDR 规范"
    上面这份规范里每个字段的含义如下，逐项对应：

    | 写法 | 名称 | 含义 |
    | --- | --- | --- |
    | `program KVSTORE` | 程序（program）名 | 我们要创建的服务名，具体说是一个键值存储 |
    | `= 0x20000001` | 程序号（program number） | 该服务在 `rpcbind` 上的标识；服务器用它来把入站请求匹配到这个服务 |
    | `version KVSTORE_V1` | 版本（version）名 | 该服务的一个版本；一个 program 可以包含多个 version 块 |
    | `= 1` | 版本号（version number） | 该版本的编号，便于在生产系统中同时支持新旧版本 |
    | `int EXAMPLE(int) = 1;` | RPC 声明 | 过程名 `EXAMPLE`，接收一个 `int` 参数，返回一个 `int` |
    | `= 1`（函数后） | 过程号（procedure number） | 该函数的标识符；客户端要求「执行函数 1」时，服务器就知道要执行 `EXAMPLE` |

外层 `program KVSTORE` 块指定我们想创建的服务（具体说，是一个键值存储）。这个服务可以有多个版本，其中由内部的 `version KVSTORE_V1` 块定义的是其中一个版本。这个版本化（versioning）特性很有用，因为向后兼容（backward compatibility）在分布式系统中至关重要——在某个时刻，不同的机器可能运行着不同版本的协议。

不过，规范中最重要的部分是最内层的内容，它规定了 RPC 服务对外暴露的 API。具体说，这个 `KVSTORE` 服务目前只暴露一个 `EXAMPLE` RPC，它接收一个整数并输出一个整数。

你可能注意到每个块后面都有数字。函数后面的数字本质上是每个函数的标识符。在上面的例子里，`EXAMPLE` 被赋予数字 1，所以当客户端要求执行函数 1 时，服务器就知道去执行 `EXAMPLE` RPC。版本块后面的数字则允许你指定这个应用的多个版本，这在生产系统中可能很有用——你可能想继续支持软件的旧版本。

!!! tip "编号只要不同就行"
    你不需要完全搞懂这些字段编号在做什么，因为本作业不会真的部署多个不同版本；但请务必用**不同的**编号来区分不同的 RPC（也就是说，你实现的第二个 RPC 应当编号 2，第三个编号 3，以此类推）。

!!! example "一次 ECHO 调用的报文往返（译者整理）"
    把上面的字段拼起来，一次 `ECHO` 调用在网络上的往返大致是：

    1. 客户端 stub 把 `program = 0x20000001`、`version = 1`、`procedure = 2`（`ECHO` 的编号），以及参数（一个 XDR 编码的字符串）打包成一条 RPC 请求，发往服务器。
    2. 服务器用 `(program, version, procedure)` 三元组找到对应的服务端 stub `echo_1_svc`，反序列化出参数字符串。
    3. `echo_1_svc` 把该字符串的指针写进 static 变量并返回。
    4. rpcgen 生成的 stub 把返回值序列化成 XDR 字节流，作为回复发回客户端；客户端 stub 反序列化后把 `char *` 交给调用者。

    原文没有画出报文结构。上面第 1 步里「程序号 / 版本号 / 过程号」这三项属于 ONC RPC 的报文头（`rpcgen` 生成的 stub 会自动填好），你不需要手写它们；你需要关心的只是自己声明在 `.x` 里的参数与返回类型。

### 定义 ECHO RPC（Defining the ECHO RPC）

修改 `kv_store.x`，加入一个 `ECHO` RPC：客户端把一个消息字符串发给服务器，并在服务器的回复中收到同一个消息字符串。如果你还没看过，先看一下 [`rpcgen` 教程](https://docs.oracle.com/cd/E19683-01/816-1435/rpcgenpguide-21470/index.html) 会有帮助（仔细读到——但**不包括**——Example 3-2 为止，那里有本节所需的全部信息）。

这个 RPC 的功能，你将在下一部分实现。

<!-- 原文页面：docs/rpc-implementation/ -->
## RPC 实现（RPC implementation）

现在你已经在协议里规定了 `ECHO` RPC，接下来要实现它真正的功能。

### 示例（Example）

为了让你对 RPC 的实现长什么样有个概念，`server.c` 里已经给出了 `EXAMPLE` RPC 的实现。

```
int* example_1_svc(int *argp, struct svc_req *rqstp) {
  static int result;
  result = *argp + 1;
  return &result;
}
```

这段代码就是服务器在收到客户端的 `EXAMPLE` RPC 请求之后所运行的东西。简单说明一下它在做什么：该函数接收一个指针，指向从客户端收到的值，解引用它并给收到的值加 1，然后返回一个指向这个新值的指针。返回值随后会被 `rpcgen` 生成的桩代码序列化并发回客户端。

如果你运行 `make`，你会看到一个错误，因为你在 `KVSTORE` 的程序规范里定义了 `ECHO` RPC，但还没有实现对应的服务端函数。

### 实现 ECHO（Implementing ECHO）

现在在 `server.c` 里实现 `ECHO` RPC，使它把收到的消息字符串原样回显给客户端。**在把 `ECHO` RPC 加入 `kv_store.x` 并运行 `make` 之后**，你应当能在 `kv_store.h` 中找到 `echo_1_svc` 的函数签名——这就是你需要加到 `server.c` 里实现的函数。你可能想复制现有的 `example_1_svc` 函数，并相应地改掉参数类型与返回类型，以确保你遵循了正确的约定。

在你的实现里，首先需要像 `EXAMPLE` RPC 那样从 RPC 请求中取回消息字符串，然后把这个消息字符串放回回复里。这里你不需要用 `malloc` 或 `free`，但你需要把字符串的指针放进一个 static 变量——就像 `EXAMPLE` RPC 的 stub 那样（栈上的变量在函数一返回时就失效了）。

**继续往下之前，请确认你的代码现在能用 `make` 编译通过。**

<!-- 原文页面：docs/issuing-rpcs/ -->
## 发起 RPC（Issuing RPCs）

现在你已经完整实现了 `ECHO` RPC。接下来你要从客户端调用它。

### 示例（Example）

`kv_store_client.c` 里的 `example` 函数展示了一个发起 RPC 的例子：

```
int example(int input) {
  CLIENT *clnt = clnt_connect(HOST);

  int *result;

  result = example_1(&input, clnt);
  if (result == (int *)NULL) {
    clnt_perror(clnt, "call failed");
    exit(1);
  }
  int ret = *result;
  xdr_free((xdrproc_t)xdr_int, (char *)result);

  clnt_destroy(clnt);

  return ret;
}
```

该函数先连接到 RPC 服务器，然后通过调用 `example_1` 这个客户端 stub 发起 RPC。接着它解引用返回的指针取出结果，释放 RPC 分配的内存，关闭客户端，并返回结果。

### 调用 ECHO（Calling ECHO）

现在在 `kv_store_client.c` 里实现 `echo` 函数，让它调用你刚刚实现的 RPC。你要确保自己确实向服务器发起了调用，而不是只在本地把输入返回（否则你过不了自动评分器的测试）。

我们建议复制 `example` 的实现，并改掉必要的类型，以确保你走完了所有必需的步骤。注意：你需要先用 `strdup` 复制一份返回的字符串，然后再用 `xdr_free((xdrproc_t)xdr_string, (char*)result)` 释放 XDR 结构。

用 `make` 编译你的代码。现在你应当可以用 `./server` 启动服务器，并用 `./client echo test` 调用你刚实现的函数，来测试你的 `ECHO` RPC。你应当看到输出 `test`。

<!-- 原文页面：docs/kv-store/ -->
## KV 存储（KV store）

本部分你要通过引入两个新的 RPC——`PUT` 与 `GET`——来实现一个基本的键值（KV）存储。沿用你实现 `ECHO` RPC 时用过的步骤会很有帮助。请记住，本部分你只应当编辑三个文件：`kv_store.x`、`server.c` 与 `kv_store_client.c`。

### 协议规范（Protocol specification）

在 `kv_store.x` 中定义两个新的 RPC：`PUT` 与 `GET`。

- `PUT` 需要接收一个键（key）和一个值（value），它们各自是一个由字节（`char`）组成的[变长数组（variable-length array）](https://docs.oracle.com/cd/E18752_01/html/816-1435/rpcproto-24229.html#rpcproto-27)。要接收多个参数，你需要把所有参数包进**一个** [XDR 结构体（XDR structure）](https://docs.oracle.com/cd/E18752_01/html/816-1435/rpcproto-24229.html#rpcproto-29)，并把它作为你的 RPC 的参数。
- `GET` 需要接收一个键（一个变长的 `char` 数组），并返回一个值（同样是一个变长的 `char` 数组）。
- 请记住：键和值都不一定是 NULL 结尾的（not necessarily NULL terminated）。

!!! note "用 typedef 简化代码"
    你可能想用[类型定义（type definitions）](https://docs.oracle.com/cd/E18752_01/html/816-1435/rpcproto-24229.html#rpcproto-23)来简化代码。我们已经在 `kv_store.x` 里为你定义了下面这个类型，供你的键和值使用：

    ```
    typedef char buf <>;
    ```

    正如你可以在 `kv_store.h` 里看到的，它会被编译成下面这段 C 代码：

    ```
    typedef struct {
    	u_int buf_len;
    	char *buf_val;
    } buf;
    ```

    | 字段 | 类型 | 含义 |
    | --- | --- | --- |
    | `buf_len` | `u_int` | 这段字节的长度（元素个数），变长数组在 XDR 中总带上长度 |
    | `buf_val` | `char *` | 指向字节内容的指针；内容**不一定**以 `\0` 结尾 |

### 数据结构（Data structures）

你需要在服务器里添加状态来存放键值对。由于 C 没有多少内建的数据结构，我们已经在 `server.c` 里为你提供了 [GLib](https://docs.gtk.org/glib/index.html)。

你可以用全局变量来定义状态，并在 `main` 函数里初始化它。由于这个 RPC 服务器不是多线程的（not multi-threaded），你不需要担心同步问题。

!!! tip "用 GHashTable 与 GBytes 存数据库"
    你需要使用 [`GHashTable`](https://docs.gtk.org/glib/struct.HashTable.html) 与 [`GBytes`](https://docs.gtk.org/glib/struct.Bytes.html) 来存放这个「数据库」以及其中的键和值。

    下面是一段示例代码，展示你可以如何使用这些数据结构：

    ```
    GHashTable *ht;

    void init() {
      ht = g_hash_table_new(g_bytes_hash, g_bytes_equal);
    }

    void add() {
      GBytes *key = g_bytes_new("key", strlen("key"));
      GBytes *value = g_bytes_new("value", strlen("value"));
      g_hash_table_insert(ht, key, value);
    }

    void lookup() {
      GBytes *key = g_bytes_new("key", strlen("key"));
      GBytes *value = g_hash_table_lookup(ht, key);

      g_bytes_unref(key);

      if (value != NULL) {
        long unsigned int len;
        const char *data = g_bytes_get_data(value, &len); /* Sets len = 5. */
        printf("%.*s\n", (int) len, data); /* Outputs first `len` characters of `data` ("value"). */
      }
    }
    ```

!!! note "上面示例里两行注释的翻译"
    `/* Sets len = 5. */`：把 `len` 设为 5。`/* Outputs first `len` characters of `data` ("value"). */`：输出 `data` 的前 `len` 个字符（即 `"value"`）。

### RPC 实现（RPC implementation）

在 `server.c` 里实现 `PUT` 与 `GET` RPC 的服务端 stub。相关的函数签名可以在 `kv_store.h` 里找到。

你的 stub 大致应当长成这样，不过其中的类型取决于你在 `kv_store.x` 里如何定义协议：

```
void *put_1_svc(put_request *argp, struct svc_req *rqstp) {
  static void *result;

  /* TODO */

  return &result;
}

buf *get_1_svc(buf *argp, struct svc_req *rqstp) {
  static buf result;

  /* TODO */

  return &result;
}
```

如果你 `malloc` 了任何东西，你应当在这个 stub 下一次被调用时把它 `free` 掉。这是因为 `result` 是 static 的，会在函数调用之间保留下来。例如，如果我们想在 `get_1_svc` 里 `malloc` 这个 `buf result`，我们会这样写：

```
free(result.buf_val);
result.buf_val = malloc(5);
```

对于 `GET`，如果没有与所提供的键对应的值，就返回一个长度为 0 的 `buf`。

务必像上面代码那样，从 `put_1_svc` 返回一个有效的指针。由于 `rpcgen` 内部的一些古怪实现，返回 NULL 指针可能让你的程序挂住（hang）。

!!! note "译者注"
    上面 stub 里的 `put_request` 是你自己在 `kv_store.x` 里定义的那个 XDR 结构体名（把 key 与 value 包在一起），原文在这里只是用它举了个例子，具体类型名取决于你的写法。另外，`static buf result` 之所以安全，是因为 rpcgen 生成的 stub 拿到 `&result` 之后会立刻把它 XDR 序列化出去，下一次调用再覆盖它不会影响已经发出去的回复；但这也意味着服务器是**串行**处理请求的——这也是原文说「不需要担心同步」的原因。

---

做完之后，你应当可以通过修改 `kv_store_client.c` 让它调用 `PUT` 与 `GET` 的客户端 stub，从而把键值对放进你的存储里。用[使用（Usage）](https://cs162.org/static/hw/lab-rpc/#usage)一节的说明来测试你的实现。

一个能正常工作的 `ECHO`、`PUT`、`GET` 实现，应当能让你的自动评分器拿到满分。

## 原文页面索引

1. [RPC Lab（概述、准备、使用）](https://cs162.org/static/hw/lab-rpc/) —— 主页
2. [Protocol specification（协议规范）](https://cs162.org/static/hw/lab-rpc/docs/protocol-specification/)
3. [RPC implementation（实现 `ECHO` 的服务端 stub）](https://cs162.org/static/hw/lab-rpc/docs/rpc-implementation/)
4. [Issuing RPCs（从客户端调用 `ECHO`）](https://cs162.org/static/hw/lab-rpc/docs/issuing-rpcs/)
5. [KV store（`PUT` / `GET` 与 `GHashTable`）](https://cs162.org/static/hw/lab-rpc/docs/kv-store/)
