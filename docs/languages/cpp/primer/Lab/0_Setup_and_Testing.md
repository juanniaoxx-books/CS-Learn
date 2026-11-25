---
title: Lab 0 · 环境与测试
---

!!! tip "Lab 0 · 环境与测试"
    **无章节要求 ｜ 30–60min ｜ 难度 ★☆☆**

    先把「写 → 编译 → 跑测试 → 看 sanitizer」这条流水线跑通；后面的 Lab 都按这里的约定验收。

## 工具链

- 编译器：`g++` 9+ 或 `clang++` 10+，统一用 C++11（书是 C++11 写的）：`-std=c++11`。
- 编译选项：`-Wall -Wextra -Wpedantic -O2 -g`；`-Werror` 可选，但交作业前建议开。
- 内存检查：`-fsanitize=address,undefined`（ASan + UBSan），这是 Lab 3/4 的验收必需项。
- 调试：`gdb ./a.out`，或 `lldb`；学会 `bt`、`frame`、`print`。

```bash
g++ -std=c++11 -Wall -Wextra -fsanitize=address,undefined -g \
    main.cpp sales_data.cpp -o lab1
./lab1 sales.txt
```

## 目录约定

每个 Lab 一个目录，代码不进 `docs/`（本站只放笔记和规格）：

```text
Code/CppPrimer/
├── lab0_hello/
├── lab1_bookstore/
│   ├── main.cpp
│   ├── sales_data.h
│   ├── sales_data.cpp
│   ├── tests/
│   └── Makefile
└── lab2_textquery/
```

- 头文件 `.h` 放声明，源文件 `.cpp` 放实现；**不要**在头文件里定义非 inline 函数。
- 每个 Lab 自带一个 `Makefile`（`make`、`make test`、`make clean` 三个目标就够）。

## 测试怎么写

不引入测试框架，用 `<cassert>` + 一个返回退出码的 `main` 就够：

```cpp
#include <cassert>
#include <iostream>

int failures = 0;

void expect_eq(int got, int want, const char *what) {
    if (got != want) {
        std::cerr << "FAIL " << what << ": got " << got << ", want " << want << "\n";
        ++failures;
    }
}

int main() {
    expect_eq(1 + 1, 2, "arithmetic");
    expect_eq(0, 0, "baseline");
    std::cout << (failures ? "FAILED" : "OK") << "\n";
    return failures ? 1 : 0;
}
```

- 每个验收用例一行 `expect_*`，失败时打印「哪条、期望、实际」。
- 边界用例单独写：空输入、只有一个元素、非法输入、超大输入。
- `make test` 里跑：`./labN_tests && diff <(./labN data.txt) tests/expected.txt`。

## 怎么算“过关”

一份 Lab 交付要同时满足：

- [ ] `-Wall -Wextra -Werror` 零警告
- [ ] ASan/UBSan 跑完全部用例无报错
- [ ] `tests/` 里至少 6 条断言，含 2 条边界用例
- [ ] 能对着代码讲清：每个类为什么这样设计、哪个接口是为了什么
- [ ] 不看参考实现，能重写核心的 30 行

## 使用顺序

| Lab | 建议时机 | 主要练什么 |
|---|---|---|
| Lab 0 | 现在 | 编译、测试、sanitizer |
| Lab 1 · 书店账单 | 第 10 章后（要用 `sort`） | 类 + 容器 + 算法 + 文件流 |
| Lab 2 · TextQuery | 第 12 章后 | 智能指针、共享数据、迭代器 |
| Lab 3 · StrVec | 第 13 章后 | 拷贝控制、allocator、异常安全 |
| Lab 4 · 智能指针 | 第 13 章后 | 引用计数、移动语义、RAII |
| Lab 5 · 表达式解释器 | 第 15 章后 | 抽象基类、多态、递归下降 |
| Lab 6 · MiniVector | 第 16 章后 | 模板、迭代器、特例化 |

## 使用建议

1. 先读 Lab 的「目标」和「验收用例」，**不要看提示**；自己列一下要哪些类/函数。
2. 每完成一个必做项就编译 + 跑一遍测试，别攒到最后。
3. 卡住超过 40 分钟再看页尾的 `??? tip` 提示；提示只给方向，不给代码。
4. 全部通过后，把「验收清单」勾掉，再去做下一章作业。
