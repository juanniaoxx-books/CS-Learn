# kvcore

单机内存 KV 内核：把**过期、淘汰、持久化**三处策略做成可替换层，并用同一套压测脚手架量化每次替换的 p99 / RSS / 丢数据代价。

> 这不是一个 Redis 命令子集复刻，而是一个"每个设计选择都能被数据追问"的存储内核。

## 当前状态

骨架阶段：目录、接口、文档、构建系统已就位，实现按 `docs/大厂面试/项目/kvcore/ROADMAP.md` 分阶段推进。

## 快速开始

```bash
./scripts/build.sh                 # 配置 + 编译
./build/kvcore-server --port 6380  # 启动
redis-cli -p 6380 ping            # 验证（P1 起可用）
```

## 目录

| 目录 | 职责 |
| --- | --- |
| `include/kvcore/` | public API，唯一对外暴露的头文件树 |
| `src/core/` | 自研核心库：net / protocol / storage / persistence / metrics |
| `src/server/` | 业务层：命令分发、服务组装、启动参数 |
| `tests/` | unit 单测、integration 端到端、bench 压测脚手架 |
| `scripts/` | 构建、压测、火焰图、崩溃恢复演练 |
| `docs/` | 设计文档与面试材料 |

## 文档

- [WHY](docs/大厂面试/项目/kvcore/WHY.md)：问题、定位、明确不做
- [ARCHITECTURE](docs/大厂面试/项目/kvcore/ARCHITECTURE.md)：ADR 决策表与重估条件
- [ROADMAP](docs/大厂面试/项目/kvcore/ROADMAP.md)：P0→P5 分阶段路线
- [CODE_STYLE](docs/大厂面试/项目/kvcore/CODE_STYLE.md)：C++20 规范与坏/好对照
- [TESTING](docs/大厂面试/项目/kvcore/TESTING.md)：测什么、不测什么、怎么压
- [INTERVIEW_MAP](docs/大厂面试/项目/kvcore/INTERVIEW_MAP.md)：模块 ↔ 八股 ↔ 代码证据

## 依赖策略

第三方不落 `src/`：gtest 用 FetchContent，jemalloc/liburing 用 `find_package` 可选接入，缺失时自动降级并在 `INFO` 里标注。
