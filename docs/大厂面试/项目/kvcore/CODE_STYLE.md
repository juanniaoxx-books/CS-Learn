# CODE_STYLE · kvcore 代码规范

## 0. 基线

- **语言**：C++20（`-std=c++20`，禁用编译器扩展）。
- **基线**：C++ Core Guidelines + Google Style 的排版习惯。
- **明确偏离**：函数名用 `snake_case` 而不是 Google 的 `CamelCase`——与 STL 保持一致，减少"业务代码和标准库两种手感"。
- **不主动使用**：RTTI（`dynamic_cast` / `typeid`）、异常做控制流、裸 `new/delete`。

## 1. 命名

| 实体 | 规则 | 示例 |
| --- | --- | --- |
| 类型 / 类 / struct / enum | UpperCamelCase | `EventLoop` `RespDecoder` `WalOptions` |
| 函数 / 方法 | snake_case | `write_remaining()` `active_expire_cycle()` |
| 局部变量 / 参数 | snake_case | `pending_bytes` `read_pos` |
| 成员变量 | snake_case + 后缀 `_` | `epoll_fd_` `input_` `migrate_index_` |
| 常量 / constexpr | `k` + UpperCamelCase | `kMaxBulkLen` `kRehashStep` |
| 枚举值 | `k` + UpperCamelCase | `StatusCode::kNotFound` `Verb::kGet` |
| 宏 | KVCORE_UPPER_SNAKE | `KVCORE_HAVE_JEMALLOC` |
| 命名空间 | 全小写 | `kvcore::persistence` |
| 文件名 | snake_case | `output_buffer.cpp` `test_decoder.cpp` |

缩写按"一个词"处理：`fd`、`id`、`crc` 全小写，写成 `listen_fd_` 而不是 `listenFD_`。

## 2. 注释

- **public 接口**：一律 `/** ... */` + `@brief`，必要时 `@param` `@return` `@note`；`include/kvcore/` 下每个声明都要有。
- **实现内部**：`//` 只写"为什么"，不写"做了什么"。
- **禁止**：`// i++` 这种复述；`// TODO` 必须带阶段号，如 `// [TODO: 需在实现阶段补充] P3 段尾截断分支`。

```cpp
/// @brief 追加写缓冲；内核发送队列满时保留剩余字节。
/// @note 只能在 EventLoop 线程调用，非线程安全。
class OutputBuffer {
 public:
  /// @return EAGAIN 也返回 kOk，只有真错误才返回错误码。
  Status flush(int fd);

  // 用下标而不是 erase(0, n)：避免每次写回都 memmove 整个缓冲区。
  std::size_t write_pos_ = 0;
};
```

## 3. 格式（clang-format）

根目录 `.clang-format` 基于 Google，核心改动与理由：

| 配置项 | 值 | 理由 |
| --- | --- | --- |
| `ColumnLimit` | 100 | 终端分屏能放下，又不至于频繁折行 |
| `IndentWidth` | 4 | 4 空格比 2 空格更容易数清嵌套 |
| `AccessModifierOffset` | -4 | `public:` 与 `class` 对齐层级一致 |
| `PointerAlignment` | Left | `int* p`，与类型绑定更符合 C++ 习惯 |
| `IncludeBlocks` | Regroup | 由 clang-format 强制分组排序，不靠人肉 |
| `SortIncludes` | CaseSensitive | 大小写敏感排序，结果稳定 |
| `AllowShortFunctionsOnASingleLine` | Empty | 只允许空函数一行，避免 `if (x) return;` 压缩 |
| `NamespaceIndentation` | None | 不缩进命名空间内容，减少右侧留白 |
| `SeparateDefinitionBlocks` | Always | 函数之间强制空行 |

推荐用法：编辑保存时 `clang-format -i`，CI 用 `clang-format --dry-run --Werror` 卡住不合规提交。

## 4. 静态检查（clang-tidy）

启用 `bugprone-*`、`modernize-*`、`performance-*`、`readability-*`，并显式关掉三类噪音：

- `modernize-use-trailing-return-type`：与 `snake_case` 返回类型风格冲突；
- `readability-magic-numbers`：协议里有大量 `2`、`3`、`1000`，关掉更实际；
- `bugprone-easily-swappable-parameters`：`int fd, int flags` 这类签名不可避免。

命名规则通过 `readability-identifier-naming.*` 固化（`ClassCase: CamelCase`、`FunctionCase: lower_case`、`MemberSuffix: '_'`），保证"规范"不只写在文档里。头文件过滤：`HeaderFilterRegex: '^(include|src|tests)/.*'`。

## 5. 头文件顺序

五个块，块间空一行，块内按字典序：

```cpp
#include "kvcore/net/buffer.hpp"   // 1. 对应头文件

#include <sys/epoll.h>             // 2. C 系统头
#include <unistd.h>

#include <cstddef>                 // 3. C++ 标准库
#include <string_view>

#include <gtest/gtest.h>           // 4. 第三方

#include "kvcore/base/status.hpp"  // 5. 本项目其它头文件
```

理由：对应头文件放第一，能让"头文件是否自包含"在编译期立刻暴露；系统头与标准库在前，避免第三方宏污染本项目符号。

## 6. 坏代码 vs 好代码

**坏**（命名错、按值拷贝、注释复述、头文件顺序乱、无注释）：

```cpp
#include <string>
#include "buffer.hpp"

class outbuf {
public:
  int write(std::string data);  // 返回 -1 表示失败
private:
  std::string buf;
  int fd;
};
```

**好**（同一条规范链上的所有规则同时生效）：

```cpp
#include "kvcore/net/buffer.hpp"  // 对应头文件

#include <cstddef>
#include <string_view>

namespace kvcore::net {

/// 非阻塞写缓冲：EAGAIN 时保留剩余字节，等 EPOLLOUT 续写。
class OutputBuffer {
 public:
  void append(std::string_view bytes);
  /// @return EAGAIN 也算成功；只有真错误才返回错误码。
  Status flush(int fd);

  [[nodiscard]] std::size_t write_remaining() const noexcept;

 private:
  std::string buf_;
  std::size_t write_pos_ = 0;  // 用下标而非 erase，避免每次写回都 memmove
};

}  // namespace kvcore::net
```

差异点：`outbuf` → `OutputBuffer`；`std::string` 按值 → `std::string_view`；`int` 返回值 → `Status`；`fd` 成员 → 由调用方传入；多余注释删除，只留"为什么用下标"；头文件顺序与命名空间注释补齐。

## 7. 项目特定约定

1. **fd 必须 RAII**：`listen_fd_`、`active_fd_` 在析构里关闭；进程退出前不允许泄漏 fd（P0 验证项）。
2. **`string_view` 不落成员**：只在函数调用期间有效，禁止存进 `Entry` 或跨 `read` 使用，否则缓冲区扩容即悬垂。
3. **错误走返回值**：构造函数不能返回 `Status`，失败用 `static Status create(..., std::unique_ptr<T>*)` 工厂。
4. **热路径禁止**：`std::string` 拼接、`std::endl`、同步日志、`malloc` 之外的隐式分配（如 `std::function` 捕获大对象）。
5. **单线程假设必须写出来**：`// EventLoop thread only`，P5 分支若改成多线程，注释即检查点。
6. **整数**：网络/文件格式一律定宽（`std::uint32_t`），字节序转换集中在 `persistence/` 一处。

## 8. 提交前检查清单

- [ ] `clang-format --dry-run --Werror` 通过
- [ ] `clang-tidy` 无新增告警
- [ ] `ctest` 全绿（允许 skip 的用例必须写明原因）
- [ ] 新增 public 声明有 Doxygen
- [ ] 新增 `[TODO]` 带阶段号

<!-- kvcore-sync -->
---

> 本文由项目仓库 `Code/kvcore/docs/大厂面试/项目/kvcore/CODE_STYLE.md` 同步生成，请勿在站点目录直接修改；改动后运行 `python3 scripts/sync_kvcore_docs.py`。
