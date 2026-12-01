---
title: "HW 6 · Fault-Tolerant KV Service（Raft）"
---

# HW 6: Fault-Tolerant Key-Value Service (C)

!!! info "原文与说明"
    本文是 [CS 162 HW: Fault-Tolerant Key-Value Service (C)](https://cs162.org/static/hw/hw-kvsrv/) 的中文翻译。
    该作业改编自 [MIT 6.5840](https://pdos.csail.mit.edu/6.824/) 的实验。原文由 Introduction / Background /
    Part 1: Key-Value Server / Part 2: Distributed Lock / Part 3: Raft / Part 4: Fault-Tolerant KV
    共 6 个页面组成，此处按官方侧边栏顺序合并为一篇，逐页对应。
    代码、命令、函数名、结构体名、协议字段与 URL 保持原样；原文中的站内相对链接已补全为
    `https://cs162.org/static/hw/hw-kvsrv/...` 下的绝对地址。如与英文原文有出入，以英文原文为准。
    原文版权归 CS 162 staff 所有。

!!! abstract "这个作业要做什么"
    - 从零构建一个**容错的键值存储服务**：先做单机 KV，再做分布式锁，然后实现 Raft，最后拼成复制状态机。
    - **第 1 部分**：带版本号 `put` 的单机 KV 服务器，以及一个能应付丢包的客户端（RPC + 重试 + `KV_MAYBE`）。
    - **第 2 部分**：以 KV 服务器为协调后端，实现 `lock_acquire` / `lock_release` 分布式锁。
    - **第 3 部分**：实现 Raft 的领导者选举、日志复制，以及额外加分项——持久化（`currentTerm`、`votedFor`、`log`）。
    - **第 4 部分**：把 Raft 与 KV 组合成复制状态机（RSM），并写一个在多台服务器之间轮转、能重试的集群客户端。
    - 验收方式：用 `test_kvsrv`、`test_raft`、`test_kvraft` 三个测试二进制，分批跑出全部测试通过。

!!! warning "开始前请记住"
    - 你只应修改 **`Files you will modify`** 表中列出的 6 个文件（`src/kv_single/server.c`、`src/kv_single/client.c`、`src/lock.c`、`src/kv_raft/raft.c`、`src/kv_raft/rsm.c`、`src/kv_raft/client.c`）；其余文件「应阅读但不要修改」。
    - **不要**改动 `raft_get_state` / `raft_submit` / `raft_get_committed` 的签名，测试依赖它们；**不要**改动起始代码已经接好的测试接口端点（`_test/get_state`、`_test/submit`、`_test/get_committed`）。
    - 写代码之前请**完整读一遍 [Raft 论文](https://raft.github.io/raft.pdf)**，第 5 节、第 6 节与 Figure 2 最重要。
    - Raft 的 peer 之间**只能通过 RPC** 通信（经 `r->peers`）；并且**绝不要在跨 RPC 调用时持锁**。
    - 第 4 部分里**所有操作都必须经过 Raft 日志，包括 get**；绕过 Raft 的读可能读到过期数据。
    - 三个测试二进制都会 fork 子进程做隔离，所以**一次只跑一个**；整个 Raft 测试套件应在 120 秒内跑完。

<!-- 原文页面：./ -->
## 概述（Introduction）

本作业改编自 [MIT 6.5840](https://pdos.csail.mit.edu/6.824/) 的实验。你将自底向上地构建一个容错的键值存储服务：先从一个单机（single-server）的键值存储出发，然后实现 [Raft](https://raft.github.io/raft.pdf) 共识（consensus）算法，最后把两者组合成一个复制式（replicated）服务——即使服务器崩溃或被网络分区（partition），它也能继续对外提供服务。

本作业分为四个部分：

1. **[简单键值服务器（Simple Key-Value Server）](https://cs162.org/static/hw/hw-kvsrv/kv)**：实现带版本号 `put` 的单机 KV 存储，以及通过 RPC 通信的客户端。
2. **[分布式锁（Distributed Lock）](https://cs162.org/static/hw/hw-kvsrv/lock)**：在你的 KV 存储之上构建一个锁服务。
3. **[Raft](https://cs162.org/static/hw/hw-kvsrv/raft)**：实现 Raft 共识算法，包括领导者选举、日志复制与持久化。
4. **[容错 KV 存储（Fault-Tolerant KV Store）](https://cs162.org/static/hw/hw-kvsrv/kvraft)**：把 Raft 与 KV 存储组合成复制状态机，并让你的客户端与锁都能在集群上工作。

### 准备（Getting started）

拉取起始代码（starter code），构建并确认项目能编译通过。

```
cd ~/code/personal
git pull staff main
cd kvsrv-c-starter

make
```

你会看到关于未使用变量（unused variables）与未使用参数（unused parameters）的编译警告。别担心，只要没有出现错误（error），这些警告是预期的。

构建会产出五个二进制：`kv_server`、`raft_server`，以及下面三个测试二进制。

#### 测试（Testing）

每个测试二进制都会 fork 子进程以做隔离，所以请一次只跑一个：

```
# Parts 1-2: Single-server KV and Distributed Lock
./test_kvsrv

# Part 3: Raft
./test_raft

# Part 4: Fault-tolerant KV
./test_kvraft
```

在每个二进制内部，测试会按固定顺序串行执行。要只跑其中一部分，请修改对应 `tests/*.c` 文件里的 `main()`（或者直接翻看输出）。

### 资源（Resources）

- [Raft 论文（扩展版）](https://raft.github.io/raft.pdf) —— 读它。第 5 节、第 6 节以及 Figure 2 最重要。
- [Raft 可视化](https://raft.github.io/) —— 领导者选举与日志复制的交互式演示。
- [MIT 6.5840 Raft 指南](https://thesquareplanet.com/blog/students-guide-to-raft/) —— 实现 Raft 的实用建议。

<!-- 原文页面：background/ -->
## 背景（Background）

### 代码（Code）

```
.
├── Makefile
├── lib/                           # Infrastructure library (provided)
│   ├── rpc.c / rpc.h              # RPC framework
│   ├── persister.c / persister.h  # Crash-safe file persistence
│   ├── kv_types.c / kv_types.h    # KV types (version_t, kv_err_t, kv_client_t)
│   ├── hash.c / hash.h            # Pintos hash table (for your server state)
│   ├── list.c / list.h            # Pintos intrusive list (used by hash)
│   └── cjson/                     # JSON parser (for RPC bodies)
├── bin/
│   ├── kv_server.c                # Single-server entrypoint (provided)
│   └── raft_server.c              # KVRaft peer entrypoint (provided)
├── src/
│   ├── lock.c / lock.h            # Part 2 & 4: Distributed lock
│   ├── kv_single/
│   │   ├── server.c / server.h    # Part 1: KV server
│   │   └── client.c / client.h    # Part 1: KV client
│   └── kv_raft/
│       ├── raft.c / raft.h        # Part 3: Raft consensus
│       ├── rsm.c / rsm.h          # Part 4: Replicated state machine
│       └── client.c / client.h    # Part 4: Cluster client
└── tests/
    ├── kvsrv_test.c               # Part 1-2 tests
    ├── raft_test.c                # Part 3 tests
    ├── kvraft_test.c              # Part 4 tests
    ├── network_proxy.c/.h         # Test network proxy
    └── test_common.c/.h           # Test harness
```

!!! note "目录树里的英文注释"
    上面的目录树保留了原文的英文注释，逐条含义如下：`Infrastructure library (provided)` 为基础设施库（已提供）；`Crash-safe file persistence` 为崩溃安全的文件持久化；`Pintos hash table (for your server state)` 为 Pintos 哈希表（用于你的服务器状态）；`Pintos intrusive list (used by hash)` 为 Pintos 侵入式链表（哈希表使用）；`JSON parser (for RPC bodies)` 为 JSON 解析器（用于 RPC 报文主体）；`entrypoint (provided)` 为入口（已提供）；`Distributed lock` 为分布式锁；`KV server` / `KV client` 为 KV 服务器 / KV 客户端；`Raft consensus` 为 Raft 共识；`Replicated state machine` 为复制状态机；`Cluster client` 为集群客户端；`Test network proxy` 为测试用网络代理；`Test harness` 为测试框架。

### 你将修改的文件（Files you will modify）

| 文件 | 部分 | 要实现什么 |
| --- | --- | --- |
| `src/kv_single/server.c` | 1 | 带版本号 put 的 KV 服务器 |
| `src/kv_single/client.c` | 1 | 带重试逻辑的客户端 |
| `src/lock.c` | 2、4 | 基于 KV 的分布式锁 |
| `src/kv_raft/raft.c` | 3 | Raft 共识算法 |
| `src/kv_raft/rsm.c` | 4 | 复制状态机 |
| `src/kv_raft/client.c` | 4 | 集群感知（cluster-aware）的客户端 |

### 你应阅读但不要修改的文件（Files you should read but not modify）

| 文件 | 描述 |
| --- | --- |
| `lib/rpc.h` | RPC 框架：`rpc_dispatch_fn`、`rpc_client_t` |
| `lib/kv_types.h` | KV 类型（`version_t`、`kv_err_t`、`kv_client_t`） |
| `lib/persister.h` | 崩溃安全的文件持久化 |
| `tests/test_common.*`、`tests/network_proxy.*` | 测试基础设施 |

### RPC 框架（RPC framework）

你的服务器与客户端通过 HTTP 通信，使用 `lib/rpc.h` 中定义的一套简单 RPC 框架。

#### 服务端分发（Server dispatch）

每个服务器都暴露一个如下类型的分发（dispatch）函数：

```
typedef char *(*rpc_dispatch_fn)(void *ctx, const char *method,
                                 const char *body, int client_id);
```

框架把 `POST /:method` 的 HTTP 请求路由到 `dispatch(ctx, method, body, client_id)`。你的 dispatch 负责解析 JSON 报文体、处理请求，并返回一个用 `malloc` 分配的 JSON 回复字符串（框架负责 `free` 它）。

用下面的方式启动一个 RPC 服务器：

```
uint16_t port = rpc_server_start(ctx, dispatch);
```

#### RpcClient

客户端用 `rpc_client_t` 发送 RPC：

```
rpc_client_t *rpc_client_new(const char *url, int client_id);
char *rpc_call(rpc_client_t *c, const char *method, const char *body);
char *rpc_call_timeout(rpc_client_t *c, const char *method,
                       const char *body, int timeout_sec);
```

当网络丢弃了请求或回复时，`rpc_call` 返回 `NULL`。你的客户端必须处理这种情况。

#### 定义 RPC（Defining RPCs）

这里没有 `.proto` 文件，也没有代码生成。你自己定义 RPC 的类型，并用 `cJSON` 把它们序列化成 JSON：

```
// Typed form on the stack (optional, for readability)
typedef struct {
    char *key;
} get_args_t;

// Build the JSON on the wire
cJSON *j = cJSON_CreateObject();
cJSON_AddStringToObject(j, "key", key);
char *body = cJSON_PrintUnformatted(j);
cJSON_Delete(j);

// Send it
char *reply = rpc_call(endpoint, "get", body);
```

你的 dispatch 函数对方法名做模式匹配，再把报文体解析回来：

```
char *kv_server_dispatch(void *ctx, const char *method,
                         const char *body, int client_id) {
    if (strcmp(method, "get") == 0) {
        cJSON *args = cJSON_Parse(body);
        // ... build reply ...
        cJSON_Delete(args);
        return reply;  // malloc'd
    }
    // ...
}
```

### KV 类型（KV types）

`lib/kv_types.h` 提供 KV 服务共用的类型：

#### version_t

```
typedef uint64_t version_t;
```

每个键都有一个版本号。版本 `0` 表示该键不存在。第一次成功的 `put` 把它设为 `1`，之后每次成功的 `put` 都把它加一。

#### kv_err_t

```
typedef enum {
    KV_OK = 0,       // Operation succeeded
    KV_NO_KEY,       // Key does not exist
    KV_VERSION,      // Put's version didn't match server's version
    KV_MAYBE,        // Client retried; the put may or may not have applied
    KV_WRONG_LEADER  // Not the Raft leader; try another server
} kv_err_t;
```

辅助函数 `kv_err_to_str` 与 `kv_err_from_str` 负责与线上字符串（wire strings）`"OK"`、`"NoKey"`、`"Version"`、`"Maybe"`、`"WrongLeader"` 互转。

!!! note "枚举取值的含义"
    `KV_OK`：操作成功；`KV_NO_KEY`：键不存在；`KV_VERSION`：put 的版本号与服务器上的版本号不匹配；`KV_MAYBE`：客户端重试过，该 put 可能已生效、也可能没有；`KV_WRONG_LEADER`：本机不是 Raft 领导者，换一台服务器试试。

#### kv_client_t 虚表（kv_client_t vtable）

```
typedef struct kv_client {
    void *ctx;
    void (*get)(void *ctx, const char *key,
                char **out_value, version_t *out_version, kv_err_t *out_err);
    kv_err_t (*put)(void *ctx, const char *key,
                    const char *value, version_t ver);
} kv_client_t;
```

单机客户端（第 1 部分）与 Raft 客户端（第 4 部分）都通过一个 `..._as_kv_client` 辅助函数暴露这张虚表。`lock_t`（第 2、4 部分）接收一个 `kv_client_t *`，所以同一份锁代码可以在两种后端（backend）上都工作。

### Persister

`lib/persister.h` 为 Raft 状态提供崩溃安全的文件持久化：

```
typedef struct { char path[512]; } persister_t;

void persister_init(persister_t *p, const char *path);
void persister_save(persister_t *p, const char *data);  // write-tmp + rename
char *persister_read(persister_t *p);                   // NULL if file missing; caller frees
```

你会在第 3 部分用它持久化 Raft 状态（任期、投票、日志），使服务器能在崩溃后恢复。

### 网络模拟（Network simulation）

测试框架会在客户端与服务器之间插入一个网络代理（network proxy）。该代理可以：

- **丢弃请求**：模拟请求丢失
- **丢弃回复**：模拟回复丢失（服务器处理了请求，但客户端不知道）
- **加入延迟**：模拟网络延迟
- **屏蔽特定客户端**：模拟网络分区

测试运行在两种网络模式下：

- **可靠（Reliable）**（`network_config_reliable()`）：不丢包、不加延迟
- **不可靠（Unreliable）**（`network_config_unreliable()`）：请求与回复都按 50% 概率丢弃，并加上少量随机延迟

你的实现必须同时正确处理这两种模式。

<!-- 原文页面：kv/ -->
## 第 1 部分：键值服务器（Part 1: Key-Value Server）

本部分你要实现一个单机（single-server）的键值存储，以及一个通过 RPC 与它通信的客户端。服务器存储键及其对应的值与版本号，并通过对 put 做版本号检查来支持**乐观并发控制（optimistic concurrency control）**。

### KV 服务器语义（KV server semantics）

服务器维护一张「键 → `(value, version)`」的映射表。它支持两个操作：

1. `Get(key)`：返回该键当前的值与版本号。若键不存在，返回 `KV_NO_KEY`。
2. `Put(key, value, version)`：安装或替换该键的值，但**仅当**所提供的版本号与服务器上该键的当前版本号一致时才执行。成功时服务器把版本号加一并返回 `KV_OK`；版本不匹配时返回 `KV_VERSION`。

对于尚不存在的键，服务器上的版本号是 `0`。因此要新建一个键，客户端必须用 `version = 0` 来 `put`。如果对一个不存在的键发起 put，但版本号不是 `0`，那么你应当返回 `KV_NO_KEY`。

后续的 put 必须提供当前版本号。作为延伸阅读：这正是[乐观并发控制（optimistic concurrency control）](https://en.wikipedia.org/wiki/Optimistic_concurrency_control)的工作方式——先读出当前版本号，再用读到的版本号写回。如果另一个客户端在读写之间修改了该键，版本号就会不匹配，操作失败。

### KV 服务器（KV server）

在 `src/kv_single/server.c` 中实现 KV 服务器。我们列出了几个任务供你参考，不过你不必严格按这些步骤执行。

1. **定义 RPC。** 起始代码提供了示例 JSON 辅助函数（`parse_get_args`、`parse_put_args`、`make_get_reply`、`make_put_reply`）以及负责路由的 `dispatch`。你需要补上自己需要的字段并解析它们。另外，请把公开的 get API 命名为 `PublicAPI_Get`、公开的 put API 命名为 `PublicAPI_Put`，并且**必须**使用这两个名字，这样测试才能发现你的 KV API。
2. **为 `kv_server` 添加状态。** 你需要一个数据结构来存 key/value/version 三元组。一个自然的选择是使用课程提供的 Pintos 哈希表（`lib/hash.h`），并在你的 KV 条目类型里内嵌一个 `struct hash_elem`。
3. **实现 `handle_get` 与 `handle_put`。** 这里你需要考虑同步（synchronisation），例如在 `kv_server` 结构体上用一把 `pthread_mutex_t`。

### 客户端（Client）

在 `src/kv_single/client.c` 中实现客户端。

客户端封装一个 `rpc_client_t` 端点，并通过 `kv_client_t` 虚表暴露自己。目前，请先假设网络可靠（无丢包）来实现 `client_get` 与 `client_put`：

你应当用 `rpc_call(c->endpoint, "get", body)` 发送 RPC。在可靠网络上，`rpc_call` 总是返回非 NULL 的回复。记得在完成后 `free()` 回复字符串。

#### 测试（Testing）

运行可靠网络下的测试：

```
./test_kvsrv test_reliable
```

你应当通过所有名字以 `test_reliable` 开头的测试。

### 可靠性（Reliability）

现在让你的客户端能应对不可靠网络。当 `rpc_call` 返回 `NULL` 时，说明这个 RPC 丢了，也就是请求可能从未到达服务器，或者回复被丢弃了。我们必须区分这两种情况。

1. 如果**请求**被丢弃，put 并没有发生，因此重试是安全的。
2. 如果**回复**被丢弃，put 确实发生了，重试会以 `KV_VERSION` 失败（因为版本号已经被加过了）。

当 `rpc_call` 返回 `NULL` 时，我们应当重试该 RPC。你可以用 `usleep(10 * 1000)`（10ms）在两次重试之间睡眠。然后，当某次重试返回 `KV_VERSION` 时，你应当返回 `KV_MAYBE`，告诉调用者该请求可能已经被执行过。请记住：如果你的**第一次** put RPC 调用就返回 `KV_VERSION`，客户端仍应返回 `KV_VERSION`，因为你知道该 RPC 肯定没有在服务器上执行过。

每当遇到结果被丢弃，请 `printf("WARNING: unreliable network, a message was dropped\n")`。测试会检查这一点。

!!! example "丢包下一次 PUT 的三种结局"
    设客户端持有 `version = 3`，执行 `put(k, v, 3)`，服务器成功后会把它变成 `4`。

    **情形 A：请求丢了。** 客户端 `rpc_call` 返回 `NULL` → `usleep(10 * 1000)` → 重试 `put(k, v, 3)` → 服务器仍是 `3`，匹配成功 → 返回 `KV_OK`。这是安全的，因为第一次请求根本没生效。

    **情形 B：回复丢了。** 服务器已把版本号加到 `4`，但客户端收到 `NULL` → 重试 `put(k, v, 3)` → 服务器现在是 `4`，不匹配 → 返回 `KV_VERSION`。客户端知道自己重试过，于是把 `KV_VERSION` 翻译成 `KV_MAYBE` 交给上层：这次 put 可能已经生效了。

    **情形 C：第一次调用就返回 `KV_VERSION`。** 客户端知道自己从未重试过，所以这个 `KV_VERSION` 是服务器的真实答复（版本号确实不匹配），应当原样返回 `KV_VERSION`，而不是 `KV_MAYBE`。

#### 测试（Testing）

运行全部单机 KV 测试：

```
./test_kvsrv test_reliable
./test_kvsrv test_concurrent
./test_kvsrv test_unreliable
```

<!-- 原文页面：lock/ -->
## 第 2 部分：分布式锁（Part 2: Distributed Lock）

本部分你要用自己写的 KV 服务器作为协调后端（coordination backend）来实现一把分布式锁。锁定义在 `src/lock.c` 中。

### 锁语义（Lock semantics）

`lock_t` 结构体接收一个 `kv_client_t *` 和一个锁名（lock name）。它支持两个标准操作：`lock_acquire` 与 `lock_release`。

锁状态以键的形式存放在 KV 服务器里。「已加锁」与「未加锁」两种状态怎么表示，由你自行决定。

### 锁（Lock）

在 `src/lock.c` 中实现 `lock_acquire` 与 `lock_release`。原文此处紧接着还有一句：`PublicAPI_Get` 与 `PublicAPI_Put`——「你必须按这个名字实现，这样测试才能发现 API」。

!!! note "译者注"
    原文锁页面这一句本身写得不完整（只有两个标识符加一句「You must call it this for the tests to discover the API.」），看起来是从第 1 部分的同一句要求（见第 1 部分「KV 服务器（KV server）」的任务 1）抄过来时丢了动词。按上下文理解，它要求的仍然是 KV 服务器对外暴露的那两个公开 API 名字 `PublicAPI_Get` / `PublicAPI_Put`，而不是锁自己的函数名——本部分要实现的函数是 `lock_acquire` 与 `lock_release`，它们通过 `kv_client_t` 调用这两个 API。若课程后续把这一句改顺，以 cs162.org 页面为准。

**提示（Hints）：**

- 你可以用生成一个随机值的方式（例如 `rand()`）来唯一标识各个锁客户端。
- 你应当考虑 put 因 `KV_VERSION` 失败的情形，以及这对获取锁意味着什么。
- 与[第 1 部分](https://cs162.org/static/hw/hw-kvsrv/kv#reliability)一样，你可以在重试请求之间用 `usleep(10 * 1000)` 加一个短暂的延迟。重试睡眠保持在 10–50ms 范围内。
- 你不必处理「持有锁的客户端崩溃」这种情况。正确的处理方式应当使用带超时的租约（leases with timeouts）。

#### 测试（Testing）

运行可靠网络下的锁测试：

```
./test_kvsrv test_lock_basic
./test_kvsrv test_lock_reacquire
./test_kvsrv test_lock_nested
./test_kvsrv test_lock_1_client_reliable
./test_kvsrv test_lock_2_clients_reliable
./test_kvsrv test_lock_5_clients_reliable
```

### 可靠性（Reliability）

当客户端在不可靠网络上运行时，你的锁也必须能正常工作。

!!! question "先想清楚 `KV_MAYBE` 意味着什么"
    想一想：当 `acquire` 收到 `KV_MAYBE` 时会发生什么？再回想我们在[第 1 部分](https://cs162.org/static/hw/hw-kvsrv/kv#reliability)里是在什么情况下才给出 `KV_MAYBE` 的。

你的锁应当重新读取该键，检查自己现在是否已经持有锁。

#### 测试（Testing）

运行全部锁测试：

```
./test_kvsrv test_lock
```

<!-- 原文页面：raft/ -->
## 第 3 部分：Raft（Part 3: Raft）

本部分你要实现 [Raft](https://raft.github.io/raft.pdf) 共识算法。Raft 在一组服务器之间维护一份复制日志（replicated log），保证即使有服务器崩溃或被分区，所有服务器也对同一串命令顺序达成一致。

!!! warning "写任何代码之前，先把 Raft 论文读透"
    **写任何代码之前，先把 [Raft 论文](https://raft.github.io/raft.pdf)读透。** 对本作业而言，第 5 节、第 6 节以及 Figure 2 最重要。

你的实现放在 `src/kv_raft/raft.c` 中。

### Raft 接口（Raft interface）

起始代码定义了三个公开函数。请不要改动这些签名，因为测试需要它们。

```
/* Return (current_term, is_leader). */
void raft_get_state(raft_t *r, uint64_t *term, bool *is_leader);

/* Submit a command to the leader's log. Returns a 1-based index, or 0
   if this peer is not the leader. Always sets *term and *is_leader. */
int raft_submit(raft_t *r, const char *cmd,
                uint64_t *term, bool *is_leader);

/* Return the command at 1-based `index` if committed, else NULL.
   Caller frees. */
char *raft_get_committed(raft_t *r, int index);
```

!!! note "三个接口的语义（原文注释）"
    `raft_get_state`：返回 `(current_term, is_leader)`。`raft_submit`：把一条命令提交到领导者的日志，返回**从 1 开始**的索引；如果本 peer 不是领导者则返回 `0`；它总会被设置 `*term` 与 `*is_leader`。`raft_get_committed`：如果从 1 开始的索引 `index` 处的命令已提交，就返回该命令，否则返回 `NULL`；由调用者负责释放。

你的 Raft 还必须实现 `raft_dispatch`，用来处理来自其他 peer 的 `request_vote` 与 `append_entries` RPC。起始代码已经替你接好了用于测试观察的端点（`_test/get_state`、`_test/submit`、`_test/get_committed`）——不要修改它们。

### 领导者选举（Leader election）

实现 Raft 的领导者选举与心跳（heartbeats）。

#### 任务（Tasks）

1. **Raft 状态。** 按论文 Figure 2 描述的状态，在 `raft` 结构体里添加字段。这里你需要考虑同步——用一把 `pthread_mutex_t` 保护所有状态是最简单的选择。

2. **`request_vote` RPC。** 定义所需的参数（argument）与回复（reply）字段，并按 Figure 2 实现处理函数。用 `cJSON` 序列化线上格式（wire format，每个结构体一个 JSON 对象，整数用数字表示）。

3. **`append_entries` RPC。** 定义所需的参数与回复字段。目前处理函数只需要处理心跳（还不需要处理日志条目）。

4. **选举超时（Election timeout）。** 用 `pthread_create` 起一个后台线程，若在随机化的超时时间内没有收到心跳，就触发一次选举。你应当使用随机化的选举超时，范围是 400–800ms。如果你用循环轮询超时是否到期，每次睡眠保持在 10–50ms 范围内。测试要求旧领导者失效后 5 秒内选出新的领导者。

5. **心跳（Heartbeats）。** 当一台服务器成为领导者后，它应当定期向所有 peer 发送空的 `append_entries` RPC 以维持自己的权威。心跳间隔在 50ms 左右是合理的。

6. **实现 `raft_get_state`。** 测试通过这个函数（经 RPC）读取状态，所以在它返回真实值之前，测试会立刻失败。

#### 提示（Hints）

- Raft 的各个 peer 之间只能通过 RPC（经 `r->peers`）通信。用 `rpc_call_timeout(r->peers[i], "request_vote", body, 1)` 发送 RPC，并回想前面几个部分讲过：它在失败时返回 `NULL`。
- 开始一次选举时，你必须**并行**发送 `request_vote` RPC。开始选举的做法是：把任期（term）加一、给自己投一票，然后为每个 peer 各起一个线程（用 `pthread_create`，把它们 detach 掉，或者让它们自己释放参数后退出）。

!!! example "Raft 的状态迁移（译者整理）"
    下面的表格按论文 Figure 2 与第 5.2 节整理，便于对照你写的代码路径；原文没有这张表。

    | 当前状态 | 触发事件 | 新状态 | 需要做的事 |
    | --- | --- | --- | --- |
    | Follower | 选举超时（400–800ms 随机，未收到心跳） | Candidate | `currentTerm++`、`votedFor = me`、重置定时器、并行向所有 peer 发 `request_vote` |
    | Candidate | 收到多数派的投票 | Leader | 立即向所有 peer 发空 `append_entries`（心跳），并按 Figure 2 初始化 `nextIndex`、`matchIndex` |
    | Candidate | 选举超时，或本次选举无人获胜（选票分裂） | Candidate | 重新开始一轮选举：`currentTerm++`、给自己投票、再并行拉票 |
    | Candidate / Leader | 收到任期更高的 `term`（来自 `request_vote` 或 `append_entries`） | Follower | 更新 `currentTerm`，清空本次任期的投票与领导者身份 |
    | Follower / Candidate | 收到任期不低于自己的合法 `append_entries` | Follower | 重置选举定时器（这正是心跳维持权威的方式） |

#### 测试（Testing）

```
./test_raft test_initial_election
./test_raft test_re_election
./test_raft test_many_elections
```

### 日志复制（Log replication）

实现日志条目的追加与提交（commitment）。

#### 任务（Tasks）

1. **`raft_submit` 与 `raft_get_committed`。** 如果本服务器是领导者，就把命令追加到日志并返回从 1 开始的索引（同时设置 `*term` 与 `*is_leader = true`）。如果本机不是领导者，则返回 `0`，并令 `*is_leader = false`。

2. **改造 `append_entries` 以处理日志条目。** 领导者为每个 peer 维护 `nextIndex` 与 `matchIndex`（Figure 2），并把 follower 缺失的条目发给它。

3. **Follower 的日志处理。** Follower 必须按 Figure 2 的说明检查 `prev_log_index` 与 `prev_log_term`。发生冲突时，拒绝该 AppendEntries，好让领导者回退（back up）。

4. **提交（Commitment）。** 当多数派服务器都已复制某个条目时，领导者就可以提交它。

5. **选举限制（Election restriction）。** 见论文第 5.4.1 节。

!!! note "日志索引从 1 开始"
    注意日志的索引是从 1 开始的（1-based）。你可以把索引 0 当作一个占位条目（dummy entry）。`raft_submit` 应当返回从 1 开始的索引。

#### 提示（Hints）

- 你**绝不**应该在跨 RPC 调用时持锁。

- 当领导者发现某个 follower 的日志落后时，它需要回退 `nextIndex`。这里你可以简单地每次减一，不过论文第 7–8 页（配灰色竖线的那部分）给出了更快的做法：在 AppendEntries 的回复里带上 `conflict_index`（以及可选的 `conflict_term`），让领导者一次跳过整个冲突的任期。

#### 测试（Testing）

除了领导者选举的测试之外，你现在还应通过：

```
./test_raft test_basic_agree
./test_raft test_follower_failure
./test_raft test_leader_failure
./test_raft test_fail_no_agree
./test_raft test_fail_agree
./test_raft test_concurrent_starts
./test_raft test_rejoin
./test_raft test_backup
./test_raft test_partition
```

### 额外加分：持久化（Extra Credit: Persistence）

实现状态持久化，使 Raft 服务器能在崩溃之后恢复。

#### 任务（Tasks）

1. **识别需持久化的状态。** Figure 2 规定了哪些状态必须持久化：`currentTerm`、`votedFor` 与 `log`。

2. **每次变化都持久化。** 这些值中任何一个发生变化时，就序列化它们并通过 `persister_save(r->persister, data)` 保存。

3. **启动时恢复。** 在 `raft_new` 中用 `persister_read(p)` 读取。如果返回值非 NULL 且非空，就反序列化并恢复状态。

#### 提示（Hints）

- 把持久化抽成一个辅助函数（例如 `persist_locked`），这样每个修改状态的地方都只需要一行代码。
- `cJSON_PrintUnformatted` 与 `cJSON_Parse` 是最省事的序列化 / 反序列化方式。
- persister 是原子写入的（先写临时文件，再重命名），所以你不必担心写到一半的内容。

#### 测试（Testing）

你现在应当通过 `./test_raft` 的每一个测试，包括：

```
./test_raft test_persist
./test_raft test_figure8
./test_raft test_reliable_churn
./test_raft test_unreliable_churn
```

运行全部 Raft 测试：

```
./test_raft
```

完整的 Raft 测试套件应当在 120 秒内跑完。

!!! note "译者注"
    持久化在原文中标注为**额外加分（Extra Credit）**项，但原文同时明确要求：实现之后 `test_persist`、`test_figure8`、`test_reliable_churn`、`test_unreliable_churn` 都属于「你现在应当全部通过」的范围。其中 `test_figure8` 从命名看对应论文 Figure 8 那个关于「提交前任期条目」的经典反例（论文第 5.4.2 节），做这个测试时值得回去读一遍那一节。

<!-- 原文页面：kvraft/ -->
## 第 4 部分：容错 KV 服务（Part 4: Fault-Tolerant KV Service）

在最后这部分，你要把自己的 Raft 实现与复制状态机（replicated state machine, RSM）组合起来，构建一个**容错**的键值服务。该服务在多台服务器上维护完全相同的 KV 数据库，并且只要多数派（majority）服务器存活，它就能继续对外服务。

### 架构（Architecture）

系统分为三层：

```
┌───────────┐
│   Client  │  Sends get/put RPCs to servers; retries on failure
├───────────┤
│    RSM    │  Submits operations to Raft, applies committed ops to KV state
├───────────┤
│   Raft    │  Replicates operations across the cluster
└───────────┘
```

每台服务器运行一个 `rsm_t`，它内部持有一个 `raft_t` peer。RSM 接收来自客户端的 KV RPC，把它们作为命令提交给 Raft，并把已提交的命令应用（apply）到本地 KV 状态。由于所有服务器以相同顺序应用相同的命令，它们的 KV 状态保持一致。

!!! note "分层图里三行的含义"
    `Client`：向各服务器发送 get/put RPC，失败时重试。`RSM`：把操作提交给 Raft，并把已提交的操作应用到 KV 状态。`Raft`：在整个集群内复制这些操作。

### 复制状态机（Replicated State Machine）

在 `src/kv_raft/rsm.c` 中实现 RSM。

起始代码已经把 `"get"` 与 `"put"` 两个 RPC 路由到你的 `rsm_handle_get` 与 `rsm_handle_put` 函数（未知的 RPC 会转发给内部的 Raft，用于 peer 之间的通信——这一点你不应该改动）。

#### 任务（Tasks）

1. **把操作提交给 Raft。** 当 RSM 收到 `get` 或 `put` 时，把该操作序列化成命令字符串（用 JSON 最省事），并调用 `raft_submit(r->raft, cmd, &term, &is_leader)`。如果返回的索引是 `0`，就向客户端返回 `KV_WRONG_LEADER`。

2. **等待提交。** `raft_submit` 成功之后，你需要等待自己拿到的那个索引上的命令被提交。可以在一个后台的 applier 线程里轮询 `raft_get_committed(r->raft, index)`，也可以用一个 `pthread_cond_t`，由 applier 在有新条目提交时发信号。如果你在两次轮询之间睡眠，请用 `usleep(10 * 1000)` 这样较短的延迟，并把睡眠保持在 10–50ms 范围内。

3. **应用已提交的操作。** 维护你自己的 KV 状态（一张用 `pthread_mutex_t` 保护的哈希表就可以），当某个已提交的命令与你提交的那条一致时，就应用它并把结果返回给 RPC 处理函数。

4. **处理领导者变更。** 如果在等待提交期间 Raft 的领导者发生了变更（例如你那个索引上出现了另一条命令，或者已经过去了太久），就返回 `KV_WRONG_LEADER`，好让客户端到另一台服务器上重试。

!!! warning "所有操作都必须经过 Raft 日志"
    **所有操作都必须经过 Raft 日志**，包括 get。一次绕过 Raft 的 get 可能从一台已被分区在多数派之外的服务器上读到过期（stale）数据。把 get 也提交给 Raft，可以保证读取的那一刻这台服务器仍然是领导者。每个 RSM peer 都必须按顺序把**所有**已提交的日志条目应用到自己的 KV 状态，而不只是自己提交的那些，这样各副本才能保持同步。当你看到某个由别的 peer 提交的已提交条目时，把它应用到你的 KV 状态，但不要为它返回结果（这台服务器上没人在等它的结果）。

#### 提示（Hints）

- 你需要把 KV 操作编码进传给 `raft_submit` 的命令字符串里。给每个操作打上本服务器的 `me` 和一个唯一的 `id`，这样在索引 N 处等待的处理函数就能判断出：落在该位置的操作到底是**它自己的**，还是别人的。
- 小心 `raft_submit` 与「真正提交」之间的那段间隙。领导者可能发生变更，你拿到的那个索引上最终提交的可能是另一条命令。

### 客户端（Client）

在 `src/kv_raft/client.c` 中实现集群感知（cluster-aware）的客户端。客户端为每台 RSM 服务器各持有一个 `rpc_client_t *`。

#### 任务（Tasks）

1. **跟踪领导者。** 记住上一次成功响应的是哪台服务器，并优先尝试它。在结构体上放一个 `atomic_int` 会很方便。
2. **遇到 `KV_WRONG_LEADER` 时重试。** 换下一台服务器。
3. **遇到网络失败时重试**（`rpc_call_timeout` 返回 `NULL`）。换下一台服务器。
4. **正确处理 `KV_MAYBE`。** 使用与[第 1 部分](https://cs162.org/static/hw/hw-kvsrv/kv)相同的逻辑。

!!! tip "与第 1 部分的区别"
    与第 1 部分不同，客户端现在要在多台服务器之间轮转。当某台服务器返回 `KV_WRONG_LEADER` 或 RPC 失败时，就换到下一台服务器（循环回绕，wrapping around）。使用 `rpc_call_timeout(..., 1)`，这样一台已经死掉的服务器不会让客户端卡住太久。

!!! example "一次 PUT 在集群中的完整时序（译者整理）"
    下面的时序把第 4 部分的任务 1–4 与客户端的轮转逻辑串在一起，方便对照实现：

    1. 客户端向它记住的「疑似领导者」S1 发送 `put(k, v, 3)`，超时设为 1 秒。
    2. S1 收到后把操作编码成命令（带 `me = 1` 与唯一 `id`），调用 `raft_submit`，拿到索引 `7`。
    3. S1 在 applier 线程里等待索引 `7` 被提交。Raft 把该命令复制到多数派，索引 `7` 提交。
    4. S1 把索引 `7` 的命令与自己的命令比对：一致 → 应用到本地 KV 状态（版本 `3` → `4`），向客户端返回 `KV_OK`。
    5. 其余 RSM peer 的 applier 也看到索引 `7` 提交了，于是同样把它应用到各自的 KV 状态，但因为命令里的 `id` 不是自己的，不返回任何结果。
    6. 若 S1 在等待期间失去领导者身份（索引 `7` 上出现了别的命令），S1 返回 `KV_WRONG_LEADER`；客户端换到 S2 重新发起，逻辑与第 1 部分的重试完全一致。

#### 测试（Testing）

```
./test_kvraft test_basic_kvraft
./test_kvraft test_concurrent_kvraft
./test_kvraft test_leader_failure_kvraft
./test_kvraft test_persist_kvraft
./test_kvraft test_partition_kvraft
./test_kvraft test_unreliable_kvraft
./test_kvraft test_many_partitions
./test_kvraft test_persist_concurrent
./test_kvraft test_persist_partition
./test_kvraft test_lock
```

!!! note "译者注：关于提交（Submission）"
    本作业的 6 个页面里**没有**单独的「提交」页面，原文也没有给出 Gradescope 之类的书面提交要求；验收口径就是把上面四个部分列出的测试全部跑通（`./test_kvsrv`、`./test_raft`、`./test_kvraft`）。按 CS 162 的通行做法，代码提交是通过把你个人仓库的 `main` 分支推送到 GitHub 后由自动评分器（autograder）评分的，具体流程与迟交政策见 [HW 0](HW0.md) 与课程政策页面；这部分不是本页原文内容，故只作提示。

## 原文页面索引

1. [Introduction（概述）](https://cs162.org/static/hw/hw-kvsrv/) —— 主页：作业总览、准备、测试与资源
2. [Background（背景）](https://cs162.org/static/hw/hw-kvsrv/background/) —— 代码结构、RPC 框架、KV 类型、Persister、网络模拟
3. [Part 1: Key-Value Server（单机 KV 服务器）](https://cs162.org/static/hw/hw-kvsrv/kv/)
4. [Part 2: Distributed Lock（分布式锁）](https://cs162.org/static/hw/hw-kvsrv/lock/)
5. [Part 3: Raft（领导者选举、日志复制、持久化）](https://cs162.org/static/hw/hw-kvsrv/raft/)
6. [Part 4: Fault-Tolerant KV（复制状态机与集群客户端）](https://cs162.org/static/hw/hw-kvsrv/kvraft/)
