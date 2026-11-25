# ARCHITECTURE · 决策记录（ADR 风格）

> 一行一个决策。状态列：**已定**（不再轻易改）/ **当前阶段**（先这样做，P 阶段结束复核）/ **待重估**（有明确触发条件）。

## 1. 核心决策表

| # | 决策点 | 可选方案 | 选择 | 理由 | 代价 | 状态 / 重估条件 |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | IO 模型 | select / poll / epoll LT / epoll ET / io_uring | **epoll ET** | 一次事件把数据读干净，减少 `epoll_wait` 唤醒次数；与 Redis 同路线便于对照 | 必须循环读到 `EAGAIN`；写侧必须自己缓冲 | 已定。重估：syscall 占比 > 30% 或 copy 占比 > 40% 时评估 `io_uring` |
| D2 | 并发模型（锚点 A） | 单 Reactor 单线程 / 多 Reactor 分片 / 每连接一协程 | **单 Reactor 单线程** | 无锁、无伪共享、p99 可预测、调试成本最低 | 吃不满多核 | 当前阶段。重估：单核打满且 `perf` 显示 dict+协议占比 > 50% |
| D3 | 线程间模型 | 全局锁 / 分片锁 / MPSC 队列 | **MPSC 队列**（仅 P5 实验分支） | 为分片模型预留，不污染主路径 | 多一次拷贝 | 当前阶段（主库未启用） |
| D4 | 哈希表（锚点 A/B） | `std::unordered_map` / 开放寻址（robin hood）/ 链地址 + 渐进式 rehash | **链地址 + 渐进式 rehash** | 桶编号稳定，SCAN 游标才可能不重不漏；rehash 不产生 O(n) 停顿 | 每节点一次指针跳转的 cache miss；每 entry 16B 指针 | 已定。重估：热点 key 集中且 miss 明显时评估 robin hood |
| D5 | 过期（锚点 B） | 惰性删除 / 每 key 一个 timerfd / 时间轮 / 惰性 + 抽样 | **惰性删除 + 主动抽样** | 无每 key 定时器对象，内存与实现都省 | 过期键滞留，RSS 回落滞后 | 已定。重估：集中过期导致 RSS 抖动超阈值 |
| D6 | 淘汰（锚点 B） | 精确 LRU（双向链表）/ 近似 LRU（采样）/ LFU | **近似 LRU，采样 5** | 省 16B/key 链表指针；与 Redis 同策略便于对照 | 命中率略低于精确 LRU | 已定。重估：命中率差距 > 5% 时调采样数 |
| D7 | 持久化（锚点 C，反面选择） | AOF everysec + fork rewrite / WAL + group commit + 段滚动 / 不做 | **WAL + group commit + 段滚动** | 无 fork 停顿、无 COW 内存翻倍；只读段天然就是 checkpoint | 段合并写放大、恢复要重放尾段 | 已定。重估：合并 CPU 占比 > 20% 时改 tiered compaction |
| D8 | 协议 | 完整 RESP / RESP 子集 / 自定义二进制 | **RESP 子集** | `redis-cli` 直接验证，抓包可读 | 不支持 inline 命令的边角语法 | 当前阶段 |
| D9 | 错误处理 | 异常 / `Status` / `expected<T, Status>` | **`Status` + `expected`** | 热路径零异常开销，错误必须显式处理 | 调用点啰嗦 | 已定 |
| D10 | 内存分配 | glibc malloc / jemalloc / 自研 arena | **jemalloc** | 碎片可控，`stats` 可归因 | 多一个依赖；首次 touch 的缺页 | 当前阶段。重估：与 glibc 差值 < 5% 则去掉依赖 |
| D11 | 日志 | spdlog / 自研 / 无 | **spdlog（仅慢路径）** | 不把时间花在日志轮子上 | 编译期依赖 | 已定 |
| D12 | 定时任务 | 每 key 定时器 / 单一 cron | **单一 cron + 最小堆** | 只维护一个定时器对象，避免 O(n) | 精度 100ms 级 | 已定（与 D5 配套） |
| D13 | 构建拆分 | 单库 / core + server 两库 | **两库** | 强制边界，core 可脱离 socket 单测 | 多一层 CMake | 已定 |

## 2. 决策依赖（改一个会牵动谁）

```
D2 单线程 ──> D3（暂不需要 MPSC）──> D12（cron 定时器足够）
D4 渐进式 rehash ──> D5/D6（采样扫描必须能安全遍历）
D7 WAL ──> D8（不需要 SHUTDOWN 前先落 RDB）
D1 ET ──> 写侧缓冲（buffer.cpp 的 write_remaining）
```

改 D2 为多分片时，D3/D5/D6/D12 全部要重做；改 D7 为 AOF+fork 时，D3 的 commit 线程也要跟着变。这就是面试里可以主动讲的"耦合点"。

## 3. 锚点 → 决策映射

| 契约锚点 | 对应决策 | 一句话结论 |
| --- | --- | --- |
| A 并发模型 | D2 / D3 | 单线程换 p99 可预测 + 零同步开销，代价是多核闲置 |
| B 过期与淘汰 | D5 / D6 | 用内存滞后换掉每 key 定时器和 16B 链表指针 |
| C 持久化 | D7 | 用段合并的写放大换掉 fork 的停顿与 COW 翻倍 |

## 4. 重估记录

| 日期 | 决策 | 触发数据 | 结论 |
| --- | --- | --- | --- |
| — | — | [TODO: 需在实现阶段补充 — P4 压测后回填] | — |

<!-- kvcore-sync -->
---

> 本文由项目仓库 `Code/kvcore/docs/大厂面试/项目/kvcore/ARCHITECTURE.md` 同步生成，请勿在站点目录直接修改；改动后运行 `python3 scripts/sync_kvcore_docs.py`。
