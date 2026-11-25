# INTERVIEW_MAP · 模块 ↔ 八股 ↔ 代码证据

> 用法：面试前按"模块"过一遍，每个知识点都要能落到一个文件/符号上。指不出代码的，就是没做过。

## 1. 模块映射表

| 模块 | 可追问的知识点 | 我能在项目中指出的证据 |
| --- | --- | --- |
| 事件循环 | epoll LT vs ET、`EAGAIN`、`EPOLLRDHUP`、惊群、为什么 ET 必须读到空 | `src/core/net/event_loop.cpp` 的 `poll_once()`；`include/kvcore/net/event_loop.hpp` |
| 连接管理 | 非阻塞写、半关闭、fd 泄漏、TIME_WAIT、`SIGPIPE` | `src/core/net/connection.cpp` 的 `on_readable()/on_writable()` |
| 输出缓冲 | TCP 粘包/半包、写缓冲上限与背压、`sendmsg` 分散写 | `src/core/net/buffer.cpp` 的 `OutputBuffer::write_remaining()` |
| 协议解析 | 增量解析、长度前缀、内存放大攻击、`string_view` 生命周期 | `src/core/protocol/decoder.cpp` 的 `RespDecoder::next()`、`kMaxBulkLen` |
| 哈希表 | 负载因子、冲突处理、渐进式 rehash、SCAN 游标、迭代器失效 | `src/core/storage/dict.cpp` 的 `rehash_step()`、`scan()`、`migrate_index_` |
| 过期 | 惰性删除 vs 定时删除、时钟回拨、单次扫描的 CPU 上限 | `src/core/storage/expire.cpp` 的 `active_expire_cycle()`、`kSampleSize` |
| 淘汰 | LRU / LFU / 近似 LRU、采样命中率、内存水位 | `src/core/storage/evict.cpp` 的 `evict_if_needed()`、`kLruSample` |
| 持久化 | `fsync` vs `fdatasync`、group commit、write amplification、crash consistency | `src/core/persistence/wal.cpp` 的 `append()`、`commit_loop()`、`committed_seq()` |
| 段管理 | 文件格式、CRC32、截断恢复、compaction | `src/core/persistence/segment.cpp` 的 `roll()`、`replay_tail()`、`kRecordMagic` |
| 内存 | 分配器选型、RSS 与虚拟内存、碎片、jemalloc arena | `src/core/metrics/metrics.cpp` 的 `render()`；`scripts/perf_flamegraph.sh` |
| 并发 | 单线程模型、内存序、伪共享、MPSC 队列 | `ARCHITECTURE.md` D2/D3；P5 分支 `experiment/sharded` |
| 构建 | 静态库拆分、FetchContent、编译告警、LTO | `CMakeLists.txt`（`kvcore_core` / `kvcore_server`） |
| 测试 | 假时钟、oracle 对拍、skip 语义 | `tests/unit/test_dict.cpp`、`tests/CMakeLists.txt` |
| 压测 | p99、coordinated omission、open-loop vs closed-loop | `tests/bench/loadgen.cpp`、`tests/bench/bench_plan.md` |
| 性能分析 | `perf record`、火焰图、syscall 占比、cache miss | `scripts/perf_flamegraph.sh` |

## 2. 项目级追问（大概率从简历直接打过来）

| 追问 | 回答骨架 | 落点 |
| --- | --- | --- |
| 为什么单线程？多核不是浪费吗？ | 结论：先吃 p99 可预测性 → 数据：单核 QPS 与 2/4/8 核扩展比 → 反例：分片后热点 key 的 p99 反而更差 | 锚点 A、D2、P5 分支 |
| 为什么不用 fork 做快照？ | 结论：fork 停顿随堆线性增长 → 数据：fork 耗时与 COW 缺页数 → 反例：段滚动恢复更慢但可接受 | 锚点 C、D7 |
| 你的 QPS 怎么测的？ | 结论：open-loop 定速 + 记录 intended_at → 数据：E1 矩阵 → 反例：closed-loop 会把 p99 压好看 | `bench_plan.md`、`loadgen.cpp` |
| 掉电会丢多少？ | 结论：≤ 1 个 commit 窗口 → 数据：kill -9 对账 → 边界：段文件目录项也要 fsync | `wal.cpp`、`crash_recovery.sh` |
| 内存涨了怎么办？ | 结论：先过期、再淘汰、最后拒写 → 数据：RSS 与 keys 的线性关系 → 边界：大 key 的删除是 O(1) 还是 O(n) | `expire.cpp`、`evict.cpp` |
| 让你扩到多核怎么改？ | 结论：SO_REUSEPORT + 分片 + MPSC → 代价：跨分片语义 → 数据：P5 对照 | D3、`experiment/sharded` |

## 3. 回答模板（三步，控制在 60 秒内）

1. **结论**：我选了 A，因为 B 在这个场景下代价更高。
2. **数据**：在 X 条件下测得 A 是 …，B 是 …（没有数据就说"这是待验证的假设"，别编）。
3. **边界**：如果条件变成 Y，我会重新评估，触发条件是 …。

## 4. 危险区（被问到就诚实收口）

- `io_uring` 的 SQE/CQE 细节：只做过调研，代码里是 epoll 路径 → 明说"没落地"。
- 内核 `fsync` 在 ext4 上的具体实现（journal 提交、barrier）：只知道现象，不装懂。
- Raft / 一致性：不属于本项目范围，直接说"这是另一个项目"。
- Redis 内部实现细节：只对照过策略，不逐行读过源码。

## 5. 反向提问（面试官问完，你可以问）

- "你们线上缓存层的 p99 主要花在过期扫描还是网络栈？"——把话题拉回自己的锚点。
- "这个岗位更看重单机性能优化还是分布式一致性？"——判断要不要展开 P5。

<!-- kvcore-sync -->
---

> 本文由项目仓库 `Code/kvcore/docs/大厂面试/项目/kvcore/INTERVIEW_MAP.md` 同步生成，请勿在站点目录直接修改；改动后运行 `python3 scripts/sync_kvcore_docs.py`。
