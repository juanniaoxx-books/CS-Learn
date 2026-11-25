# TESTING · 测什么、不测什么、怎么压

## 0. 原则

- 不追覆盖率数字，追"失败时能不能一眼定位到模块"。
- **不 mock 文件系统与 socket**：`fsync` 语义、`EAGAIN` 行为本身就是被验证的对象，mock 掉等于测了个假东西。
- 每个 P 阶段结束补该阶段的测试，不留到最后统一补。

## 1. 单元测试（必须测）

| 模块 | 必测点 | 手段 |
| --- | --- | --- |
| `protocol/decoder` | 逐字节喂（半包）、一次喂 3 条（粘包）、超长 bulk、负数长度、非法前缀、空参数 | 纯内存构造 `InputBuffer`，不碰 socket |
| `storage/dict` | 覆盖写、删除不存在的 key、rehash 中途 `get/erase/scan`、负载因子边界、扩容前后 key 集合一致 | `std::map` 做 oracle 对拍 |
| `storage/expire` | 注入 `FakeClock`，TTL 边界 ±1ms、过期后 `get` 返回 `nullopt`、active cycle 的删除比例 | 假时钟，不 `sleep` |
| `storage/evict` | 采样确实覆盖到"最久未访问"、`maxmemory` 边界、淘汰后 `size()` 下降 | 假时钟 + 固定 key 集合 |
| `persistence/wal` | 记录 round-trip、CRC 被破坏、尾部截断一半、`committed_seq` 单调 | 临时目录 + 真实文件 |
| `persistence/segment` | `roll` 后 `replay_tail` 能读全、合并前后 key 集合一致 | 临时目录 + `std::map` 对拍 |

关键设计：`Clock` 是接口（`include/kvcore/base/clock.hpp`），过期与淘汰的测试全部用 `FakeClock` 拨表，不允许出现 `sleep(1)` 这种慢测试。

## 2. 明确不测（及理由）

| 不测 | 理由 |
| --- | --- |
| epoll 的内核行为 | 属于内核契约，用集成测试覆盖，不 mock syscall |
| jemalloc 内部实现 | 第三方，只对账 RSS 与 `stats` 总量 |
| 段合并的性能 | 属于 bench 范畴，单测只验正确性 |
| 多线程竞争 | P5 之前没有多线程路径；有了再加 TSan |

## 3. 集成测试

起真实进程，用 `redis-cli` 当客户端，验证"端到端语义"而不是函数返回值。

| 场景 | 做法 | 期望 |
| --- | --- | --- |
| 基本读写 | `redis-cli set/get/del` | 返回值与 `redis-cli` 一致 |
| 半包 | `printf 'GET k\r' \| nc` 分两次发 | 第二段到达后才返回，不提前报错 |
| 并发 | 8 个 `redis-cli` 并发写不同 key | 全部成功，`DBSIZE` 正确 |
| 崩溃恢复 | 写 N 条 → `kill -9` → 重启 | 丢失 ≤ 1 个 group commit 窗口 |
| 段尾截断 | `truncate -s -7` 最后一个段 | 恢复到上一条完整记录，不崩 |

`tests/integration/*.sh` 由 CTest 驱动，骨架阶段返回 77 表示 skip。

## 4. 压测

**工具**：自研 `tests/bench/loadgen`（主）+ `redis-benchmark` 同参数对照（辅）。用自研的原因是标准工具默认 closed-loop，会把 p99 压得过于好看。

| 指标 | 采集方式 | 回答什么问题 |
| --- | --- | --- |
| QPS | 完成请求数 / 墙钟 | 吞吐上限 |
| p50 / p99 / p999 | 客户端直方图 | 尾延迟是否可预测 |
| RSS | `/proc/<pid>/status` | 内存是否与 key 数线性 |
| CPU user/sys | `/proc/<pid>/stat` | 瓶颈在用户态还是系统调用 |
| fsync p99 | WAL 内埋点 | 掉电窗口是否可控 |
| expire CPU 占比 | `perf top` 采样 | 抽样过期是否失控 |
| 丢数据条数 | 恢复后对账 | group commit 窗口是否达标 |

**coordinated omission**：loadgen 按固定速率 open-loop 发射，记录 `intended_at` 与 `actual_at`，延迟按 `actual - intended` 统计——服务端卡住时被拖后的请求也要计入 p99。

实验矩阵见 `tests/bench/bench_plan.md`（E1–E5）。

## 5. 测试替身策略

- **时钟**：注入 `Clock`，唯一允许的"假"依赖。
- **文件系统**：不 mock，用 `tempfile` 级目录 + 真 `fsync`，因为崩溃恢复是核心测点。
- **端口**：传 `--port 0` 让内核分配，测试里读回实际端口，避免 CI 端口冲突。
- **随机性**：`sample_keys` 的种子可注入，失败用例可复现。

## 6. CI 建议

| Job | 内容 |
| --- | --- |
| build | `-Wall -Wextra -Werror`，gcc + clang 各一 |
| unit | `ctest -R unit`，Release + Debug 两档 |
| sanitize | Debug + ASan/UBSan 跑单测；TSan 只在 P5 分支开 |
| integration | `ctest -R integration`，Linux runner（需要 epoll） |
| format | `clang-format --dry-run --Werror` |

## 7. 待补

- [TODO: 需在实现阶段补充] P3 的断电容错测试是否引入 `dm-flakey` / `libeatmydata` 模拟写丢失。
- [TODO: 需在实现阶段补充] 压测结论的基线数字（QPS / p99 / RSS）在 P4 回填本文件与 `WHY.md`。

<!-- kvcore-sync -->
---

> 本文由项目仓库 `Code/kvcore/docs/大厂面试/项目/kvcore/TESTING.md` 同步生成，请勿在站点目录直接修改；改动后运行 `python3 scripts/sync_kvcore_docs.py`。
