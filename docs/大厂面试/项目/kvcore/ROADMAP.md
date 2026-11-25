# ROADMAP · 从零到可运行

## 阶段原则

1. 每个阶段结束必须有一个**能跑、能看**的产物，禁止"先搭完美框架再填肉"。
2. 学习目标只给提示和问题，不给结论——结论要自己从代码和数据里得出，否则面试时讲不深。
3. 每个阶段都能回答一个问题；答不上来就退回上一阶段，不要带病前进。

| 阶段 | 产物 | 预计 | 主要风险 |
| --- | --- | --- | --- |
| P0 | 能回一个字节的 TCP 服务 | 1 天 | 卡在环境/编译，迟迟不见 socket |
| P1 | `redis-cli` 可用的 GET/SET/DEL | 3–5 天 | 协议半包处理写成"看起来能跑" |
| P2 | TTL + maxmemory + INFO | 3 天 | 采样过期的 CPU 占比失控 |
| P3 | WAL + 崩溃恢复 | 5–7 天 | 段尾截断的恢复分支没测 |
| P4 | 压测报告 + 火焰图 + ADR 回填 | 3 天 | 数据不可复现，结论站不住 |
| P5 | 分片实验分支（不合并） | 3 天 | 陷入多线程调试，反噬主线 |

---

## P0 · 让服务器先回一个字节（≤ 1 天）

**产物**：`./build/kvcore-server --port 6380` 起得来，`nc` 打字有回显。

**学习目标（提示，不给结论）**
- 读 `man 7 epoll` 的 Q&A 一节：ET 模式下如果这次没把数据读干净，下一次还会通知你吗？
- `accept` 出来的 fd 不设 `O_NONBLOCK` 时，阻塞会发生在哪一行？
- 客户端突然断开，`write` 会发生什么？`SIGPIPE` 默认行为是什么？

**最小实现**
- `socket / bind / listen`，`epoll_create1(EPOLL_CLOEXEC)`，注册 listen fd；
- `accept4(SOCK_NONBLOCK | SOCK_CLOEXEC)`，读 1 字节、写 1 字节；
- 不做缓冲、不做协议、不做连接管理。

**验证方式**
```bash
./scripts/build.sh && ./build/kvcore-server --port 6380 &
printf 'a' | nc 127.0.0.1 6380          # 应回显 a
ss -ltnp | grep 6380                    # 确认监听与 backlog
strace -c -p "$(pgrep kvcore-server)"   # 系统调用只该有 accept4/read/write/epoll_wait
```
客户端 Ctrl-C 后服务端不崩、fd 不泄漏（`ls /proc/<pid>/fd | wc -l` 前后一致）。

**可选深化**：处理 `EPOLLRDHUP` 半边关闭；忽略 `SIGPIPE`。

---

## P1 · 协议与单表（3–5 天）

**产物**：`redis-cli -p 6380 ping / set / get / del` 全部可用。

**学习目标（提示，不给结论）**
- RESP 的 bulk string 是长度前缀：缓冲区里只到了半行长度时，解析器应该返回什么、游标停在哪？
- 一次 `read` 进来 3 条完整命令 + 半条命令，怎么切才不丢状态？
- 为什么解析时尽量用 `string_view` 指向缓冲区，而不是先 `substr` 成 `std::string`？悬垂风险在哪？

**最小实现**
- `InputBuffer` + `RespDecoder`（增量、无跨次状态）；
- `Dict`：链地址 + 渐进式 rehash，写路径每次搬 `kRehashStep` 个桶；
- `OutputBuffer` 处理 `EAGAIN`；`Server::dispatch` 用表驱动分发。

**验证方式**
```bash
redis-cli -p 6380 set k v; redis-cli -p 6380 get k
```
单测：逐字节喂一条命令、一次喂 3 条、超长 bulk、非法前缀，见 `tests/unit/test_decoder.cpp`。

**可选深化**：实现 `SCAN` 游标，专门测"rehash 中途扫描不重不漏"。

---

## P2 · 过期、淘汰与观测（3 天）

**产物**：`EXPIRE` / `TTL` 生效；`maxmemory` 触顶后 RSS 收敛；`INFO` 有数。

**学习目标（提示，不给结论）**
- 抽样过期的期望复杂度是多少？为什么采样比例超过 25% 要"继续下一轮"？
- 每 key 一个 `timerfd` 在 1000 万 key 时多花多少内存和多少个 fd？
- 采样 5 个做 LRU，命中率会掉多少？怎么用实验估这个损失？

**最小实现**
- `Expirer`：惰性删除 + 每 100ms 一轮主动抽样；
- `LruEvictor`：`maxmemory` 超限时采样 5 个淘汰最久未访问；
- `Metrics` + `INFO`；cron 定时器挂在 `EventLoop::run_after`。

**验证方式**
- 设 1000 个 key 的 TTL，观察 `TTL` 倒计时与 `DBSIZE` 回落；
- 灌 100w key 并把 `maxmemory` 调到一半，观察 RSS 与 `evicted_keys`；
- 让 80% 的 key 集中过期，用 `perf top` 看 `active_expire_cycle` 的占比。

**可选深化**：把采样数做成配置，跑 5/10/20 的命中率曲线。

---

## P3 · 持久化与恢复（5–7 天）

**产物**：`kill -9` 后重启，group commit 窗口外的数据一条不少。

**学习目标（提示，不给结论）**
- `fdatasync` 返回成功，目录项一定安全吗？新建段文件什么时候需要 `fsync` 目录？
- 段文件尾部被截断一半，恢复时该信任长度字段还是 CRC32？
- group commit 的批越大吞吐越高、丢数据窗口越大：你的 SLA 允许多大窗口？

**最小实现**
- 记录格式：`magic | len | crc32 | payload`；
- 主线程 `write` 进 `pending_`，提交线程按 64 条或 2ms `fdatasync`；
- 段滚动（64MB）+ `replay_tail`：找到最新 checkpoint 只重放其后段。

**验证方式**
```bash
# 写 10w 条 → kill -9 → 重启 → 用 redis-cli 对账
./scripts/recover_drill.sh
# 人为截断最后一个段文件，确认能恢复到上一条完整记录
truncate -s -7 <segment>
```
记录 `fsync` 延迟直方图（P4 用）。

**可选深化**：只读段的后台合并（compaction），并测写放大。

---

## P4 · 压测、剖析与结论（3 天）

**产物**：一份可复现的 bench 报告 + 火焰图 + ADR "重估记录"回填。

**学习目标（提示，不给结论）**
- p99 与 pipeline 深度是什么关系？为什么 pipeline 越深，p99 越"好看"？
- coordinated omission 是怎么让压测结果偏乐观的？open-loop 怎么修？
- 怎么证明瓶颈在 syscall 而不是哈希表？`perf stat` 的哪个计数能说话？

**最小实现**
- `tests/bench/loadgen`：open-loop 定速发射，记录 `intended_at`；
- 跑 `tests/bench/bench_plan.md` 的 E1–E5；
- `scripts/perf_flamegraph.sh` 采火焰图。

**验证方式**：同一实验重复 3 次，QPS 波动 < 5%；火焰图热点与假设一致。

**可选深化**：与 `redis-benchmark` 同参数对比，写清楚差异来源。

---

## P5 · 分片实验分支（可选，不合并）

**产物**：`experiment/sharded` 分支上的对照数据，结论进 ADR，主线保持单线程。

**学习目标（提示，不给结论）**
- 多分片下，哪些字段会落在同一 cache line 上产生伪共享？
- 跨分片 `MGET` 怎么保证语义？两阶段提交的代价是多少？
- MPSC 队列的 backpressure 怎么反压到网络线程？

**最小实现**：`SO_REUSEPORT` 多 Reactor + 每分片独立 `Dict` + MPSC 投递。

**验证方式**：2/4/8 核扩展比；热点 key 下的 p99 抖动；与单线程版本的对照表。

**出口**：数据写进 `ARCHITECTURE.md` 的 D2 重估条件，分支归档不合并。

<!-- kvcore-sync -->
---

> 本文由项目仓库 `Code/kvcore/docs/大厂面试/项目/kvcore/ROADMAP.md` 同步生成，请勿在站点目录直接修改；改动后运行 `python3 scripts/sync_kvcore_docs.py`。
