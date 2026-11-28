# DEV_ENV · 开发环境（macOS 宿主 + Linux 容器）

> 结论先行：**宿主只做两件事——编辑代码、跑纯逻辑单测；所有网络、进程、压测相关的事都在 Linux 容器里做。**
> 这不是绕路，是项目设计前提：`ARCHITECTURE.md` 的 D1 选了 epoll ET，`WHY.md` 明确不写跨平台抽象层。

## 0. 当前状态（2026-11-25 实测）

| 检查项 | 结果 |
| --- | --- |
| colima VM | ✅ macOS 26.5.2 / arm64 / `vz` 虚拟化 / virtiofs / 4 CPU / 8 GiB |
| 容器内系统 | ✅ Ubuntu 24.04.4 aarch64；`getconf PAGESIZE` = **4096** |
| `epoll` / `accept4` | ✅ 头文件与调用都可用（`doctor` 会打印） |
| 外置盘挂载 | ✅ `/Volumes/MAC Extern` → 容器 `/src` |
| `./scripts/linux_dev.sh build` | ✅ 全量编译通过（含 FetchContent 拉 googletest） |
| `./scripts/linux_dev.sh test` | ✅ 6 个用例按预期 Skip（骨架阶段） |
| `run --port 6380` | ✅ 输出 `kvcore skeleton: not implemented yet`，退出码 1（符合骨架预期） |
| 验收工具 | ✅ `ss` / `lsof` / `gdb` / `strace` / `pgrep` / `redis-cli` 均可用 |

**P0 开工前，这张表必须全绿。** 环境有任何一项红，先修环境，别带着问题写代码——你会把环境的锅记到自己的逻辑上。

## 1. 为什么必须在 Linux 上跑

| 项目依赖 | Linux | macOS | 影响 |
| --- | --- | --- | --- |
| `epoll`（D1） | ✅ | ❌ 只有 kqueue | `EventLoop` 要整层重写 |
| `accept4(SOCK_NONBLOCK\|SOCK_CLOEXEC)` | ✅ | ❌ 没有 `accept4` | 只能 `accept` + 两次 `fcntl` |
| `EPOLLRDHUP`（半关闭） | ✅ | ❌ | 断连检测逻辑不同 |
| ET 语义（必须读到 `EAGAIN`） | ✅ | kqueue 的 `EV_CLEAR` 只是相似 | **面试叙事直接失效** |
| `fsync` / `fdatasync`（D7） | ✅ | ✅ | 持久化层可移植 |
| `clock_gettime(CLOCK_MONOTONIC)` | ✅ | ✅ | `SteadyClock` 可移植 |

**不要在 macOS 上补一条 kqueue 分支。** 三个理由：

1. 违背 `WHY.md` 的"不做跨平台抽象"，等于自己给自己加一倍工作量；
2. 面试时你讲的是"我做了跨平台"，而不是"我为什么选 ET、边界在哪"——**把最强的锚点砍了**；
3. 两套 IO 路径意味着两套 bug、两套压测结论，P4 的数字会失去可比性。

## 2. 宿主 vs 容器：谁干什么

| 层 | 代码 | 宿主（macOS）能跑 | 说明 |
| --- | --- | --- | --- |
| `base/` | `Status` `Clock` | ✅ | 纯 C++ |
| `storage/` | `Dict` `Expirer` `LruEvictor` | ✅ | **算法题全在这，宿主上调最快** |
| `protocol/` | `RespDecoder` | ✅ | 纯 C++，`string_view` 生命周期是重点 |
| `persistence/` | `Wal` `SegmentManager` | ✅ | POSIX 文件 API 两边都有 |
| `net/` | `EventLoop` `Acceptor` `Connection` | ❌ | epoll 专用 → **容器** |
| `server/` | 装配 + 分发 | ❌ | 依赖 `net/` → **容器** |
| `tests/bench` + 火焰图 | loadgen | ⚠️ | 容器能跑功能，`perf` 另说（见 §7） |

宿主上只想跑单测的话：

```bash
cmake -S . -B build-mac -DKVCORE_BUILD_TESTS=ON
cmake --build build-mac -j8
ctest --test-dir build-mac --output-on-failure
```

`build-mac/` 不在 `.gitignore` 里，别把它提交上去（顺手加一行 `build-mac/` 到 `.gitignore` 更好）。

## 3. 一次性安装（已完成，可复现）

```bash
brew install colima docker        # colima 0.10.3 / lima 2.3.0 / docker CLI 29.10.0
colima start --cpus 4 --memory 8 --disk 40 \
             --mount "$HOME:w" --mount "/Volumes/MAC Extern:w"
```

国内网络需要额外配置 Docker 镜像加速（否则 `docker pull` 直接超时），写进 `~/.colima/default/colima.yaml` 后 `colima restart`：

```yaml
docker:
  registry-mirrors:
    - https://docker.m.daocloud.io
    - https://docker.1ms.run
    - https://docker.1panel.live
```

第二个 `--mount` 是**本仓库在外置盘上的必要配置**，见 §5。`colima start` 首次会下载约 1GB 的 Ubuntu 镜像到 `~/Library/Caches/colima/caches`，慢或超时都是网络问题，**重跑一次即可**（断点续传）。

## 4. 日常命令（推荐只用这一组）

```bash
./scripts/linux_dev.sh up                 # 启动 VM + 构建镜像 + 创建容器（幂等）
./scripts/linux_dev.sh shell              # 进容器，随便玩
./scripts/linux_dev.sh build              # 容器内 ./scripts/build.sh
./scripts/linux_dev.sh test               # 容器内 ctest
./scripts/linux_dev.sh run --port 6380    # 容器内启动服务
./scripts/linux_dev.sh doctor             # 环境体检（版本/挂载/页大小/epoll）
./scripts/linux_dev.sh down               # 删容器（镜像和 VM 保留）
```

容器内已装：`build-essential` `cmake` `git` `gdb` `strace` `libjemalloc-dev` `redis-tools` `netcat-openbsd`。

两个刻意的设计：

- **`build/` 是 named volume（`kvcore-build`），不是外置盘目录。** 编译产生几千个文件，走 virtiofs 到外置盘会慢到怀疑人生；放 VM 磁盘里最快。代价：宿主上看不到 `build/` 产物，压测数据要从容器里拷出来。
- **端口 6379–6390 已映射到宿主。** 所以 P1 之后你可以直接在 macOS 上用 `redis-cli -p 6380` 连容器里的服务，这就是项目要求的"redis-cli 可直连"验证方式。

## 5. 外置盘挂载（最容易踩的一脚）

colima 默认只挂 `$HOME`。本仓库在 `/Volumes/MAC Extern/...` 下，**不配 `--mount` 的话容器里 `/src` 是个空目录**，`cmake` 会报找不到 `CMakeLists.txt`。

`linux_dev.sh up` 会自动检测这种情况并直接报错，不会让你对着空目录发呆。

要改挂载范围：编辑 `~/.colima/default/colima.yaml` 的 `mounts:`，然后 `colima stop && colima start`（挂载变更需要重启 VM）：

```yaml
mounts:
  - location: ~
    writable: true
  - location: "/Volumes/MAC Extern"
    writable: true
```

路径带空格没问题（YAML 加引号即可）。

## 6. P0 验收清单（**判据必须在容器内**）

### 6.1 先记住这个假信号

colima 把 6379–6390 **整段**转发到宿主（宿主上是 `ssh` 进程在 `LISTEN`，不是你的服务）。所以：

```bash
nc -z -v 127.0.0.1 6380   # → "succeeded!"，exit=0
nc -z -v 127.0.0.1 6381   # → 也 "succeeded!"，容器里根本没有这个服务
```

**宿主侧任何"端口连上了"的结论都是假的**，它只能证明转发器活着。P0 的验收必须在容器内做。

### 6.2 三段式判据（容器内，从上到下）

```bash
# 1) 进程在不在
pgrep -a kvcore-server

# 2) 端口在不在（这一步骗不了人）
ss -ltn | grep :6380
# 期望：LISTEN 0 128 0.0.0.0:6380 0.0.0.0:*

# 3) 数据通不通（容器内直连，不经过转发）
printf 'a' | nc -w 1 127.0.0.1 6380
# 期望：输出 a
```

三条全过，再用宿主 `redis-cli -p 6380 ping` 验证转发链路。**顺序不能反**：先证明服务活着，再谈网络可达。

### 6.3 syscall 对账

```bash
strace -c -p "$(pgrep kvcore-server)"
```

期望：**只有 `accept4` / `read` / `write` / `epoll_wait` / `epoll_ctl`**。出现 `select`、`poll` 说明 IO 模型跑偏；出现 `futex` 说明你偷偷起了线程（P0–P4 是单线程）。

客户端 Ctrl-C 后服务端不能崩，`ls /proc/<pid>/fd | wc -l` 前后要一致（fd 泄漏检查）。

## 7. 已知差异与坑

| 坑 | 影响 | 处理 |
| --- | --- | --- |
| **VM 内页大小是 4KB**（实测 `getconf PAGESIZE` = 4096，和 x86 一致） | 无 | 宿主的 16KB 页不进容器；**别信"Apple Silicon 一定 16K"的传言，自己 `getconf` 一下** |
| `perf` 在容器里不可靠（VM 内核与 `linux-tools` 版本不匹配） | P4 火焰图 | 用云主机或 UTM + Ubuntu 真机；或先只跑 `loadgen` 的数字 |
| 容器内是 `root` | 容器里生成的文件宿主看到属主是 root | 只在容器里编译，不在容器里改源码/提交 |
| **`kvcore/` 不是 git 仓库根**（真根是它的祖父目录 `Computer Sciences/`） | 容器里 `git status` 报 `not a git repository` | **`git` 一律在宿主做**；容器只负责编译和跑 |
| 外置盘走 virtiofs | 编译、`git status` 变慢 | 已用 named volume 承接 `build/`；`git` 操作回宿主做 |
| 容器随 VM 停止而停止 | `docker: Error response ... not running` | `./scripts/linux_dev.sh up` 会自动 `docker start` |
| 时区 | 容器是 UTC，日志时间和宿主差 8 小时 | 看日志时心里减/加；不要为此改 `TZ`（会影响过期时间测试的心智） |

## 8. 故障排查

| 症状 | 原因 | 处理 |
| --- | --- | --- |
| 宿主 `nc 127.0.0.1:638x` 永远"连接成功" | 6379–6390 被 colima 整段转发，宿主上是 `ssh` 进程在 LISTEN | 判据改到容器内：`pgrep` / `ss -ltn` / 容器内 `nc`，见 §6 |
| `Cannot connect to the Docker daemon` | context 没指向 colima | `docker context use colima`，或 `./scripts/linux_dev.sh doctor` |
| `failed to resolve reference ... i/o timeout` | Docker Hub 被墙 | §3 配 `registry-mirrors`，`colima restart` |
| `error getting credentials ... docker-credential-desktop` | `~/.docker/config.json` 残留 Docker Desktop 的 `credsStore` | 删掉该字段（colima 不需要凭据助手）：`python3 -c "import json,pathlib;p=pathlib.Path.home()/'.docker/config.json';d=json.load(p.open());d.pop('credsStore',None);json.dump(d,p.open('w'),indent=2)"` |
| `error during image download ... connection timed out` | GitHub release 资源被墙/抖动 | 重跑 `colima start`；仍不行就挂代理后重试 |
| `colima start` 卡在 `creating and starting` | 首次下载镜像 | 正常，等待；`du -sh ~/Library/Caches/colima/caches` 看进度 |
| 容器里 `/src` 为空 | 外置盘没挂进 VM | §5，或 `./scripts/linux_dev.sh doctor` |
| `apt-get` 很慢 | 官方源慢 | 镜像里可换 `mirrors.tuna.tsinghua.edu.cn`（改 `scripts/linux_dev.Dockerfile` 后 `docker rmi kvcore-dev:24.04` 重建） |
| 磁盘爆了 | VM 磁盘 40G 被镜像/构建占满 | `docker system prune -af`；必要时 `colima delete` 重来 |

### 8.1 镜像下载龟速/超时（国内网络常见）

`colima start` 拉的镜像在 GitHub Releases，直连经常 0 字节。colima 的缓存规则是：**文件名 = `sha256(镜像URL)`**，命中即跳过下载且不校验摘要。所以可以自己下了塞进去：

```bash
URL='https://github.com/abiosoft/colima-core/releases/download/v0.10.4/ubuntu-24.04-minimal-cloudimg-arm64-docker.raw.gz'
H=$(printf '%s' "$URL" | shasum -a 256 | cut -d' ' -f1)
C=~/Library/Caches/colima/caches

# 分 12 段并发下载（单连接会被限速到几十 KB/s，分段能到几 MB/s）
# 下完拼起来，校验 sha512 与 colima 内置的 images.txt 一致
gunzip -c "$C/$H" > "$C/$H.raw"    # qemu-img 存在时，缓存命中要求 .raw
colima start
```

两个坑：

- 单连接被限速时**分段并发**比换镜像源有效（`gh-proxy.com` 短连接能到 800KB/s）；
- 本机装了 `qemu-img` 时，缓存命中路径检查的是 `<hash>.raw`（未压缩），不是 `<hash>`，所以必须解压一份。

## 9. 与 ROADMAP 的对应

| 阶段 | 在宿主 | 在容器 |
| --- | --- | --- |
| P0 回一个字节 | — | ✅ 全部 |
| P1 协议 + 单表 | Dict/Decoder 单测 | epoll 联调、`redis-cli` 验证 |
| P2 过期淘汰 | **Expirer/LruEvictor 单测（假时钟）** | `INFO`、RSS 观察 |
| P3 WAL 恢复 | WAL 记录格式单测 | `kill -9` 演练、`truncate` 截断恢复 |
| P4 压测 | — | `loadgen`；火焰图看 §7 |

**一句话记法：写算法在宿主，跑网络在容器。** 两边共用同一个源码目录，不需要来回 `git push`。
