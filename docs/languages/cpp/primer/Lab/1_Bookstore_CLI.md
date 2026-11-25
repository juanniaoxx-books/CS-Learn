---
title: Lab 1 · 书店账单 CLI
---

!!! tip "Lab 1 · 书店账单 CLI"
    **覆盖 §1–2、§7、§9–10、§14 ｜ 建议 6–8h ｜ 难度 ★★☆**

    从文件读销售记录，按 ISBN 汇总，按金额排序输出报表。第一次把「类 + 容器 + 算法 + 文件流 + 错误处理」串起来。

## 目标

- 能独立设计一个小类的接口：构造函数、`const` 成员函数、友元 IO 运算符
- 会把「读文件 → 解析 → 汇总 → 排序 → 输出」拆成各自可测的函数
- 坏数据不崩溃：跳过并计数，而不是直接退出

## 需求（必做）

1. 用法：`./lab1 <input.txt> [-o output.txt]`；不带参数打印用法并返回 1。
2. 每行格式 `ISBN 数量 单价`，ISBN 不含空白；数量为正整数，单价为浮点数。
3. 按 ISBN 汇总：总数量、总金额；平均价 = 总金额 / 总数量。
4. 输出列：`ISBN  数量  金额  均价`，金额与均价保留两位小数；按总金额**降序**排列，金额相同按 ISBN 升序。
5. 坏行（字段数不对、数字非法、数量 ≤ 0）跳过，最后在标准错误输出 `skipped N lines`。
6. 空输入：标准输出打印 `no data`，退出码 0。
7. 打不开输入文件：标准错误打印原因，退出码 2。

## 进阶（选做）

- 折扣：数量 ≥ 10 打 9 折，用**函数对象 / 策略类**实现（§14.8），折扣规则可替换。
- `-` 表示从标准输入读；`-o -` 表示写标准输出。
- 同一功能写两版：`std::map` 汇总 vs `vector` + `sort`，写半页比较取舍。

## 接口建议（可以改，但要能讲清为什么）

```cpp
class Sales_data {
public:
    Sales_data() = default;
    Sales_data(const std::string &isbn, unsigned units, double price);

    const std::string &isbn() const;
    unsigned units() const;
    double revenue() const;
    double average_price() const;

    Sales_data &operator+=(const Sales_data &rhs);

private:
    std::string bookNo_;
    unsigned units_ = 0;
    double revenue_ = 0.0;
};

std::istream &operator>>(std::istream &, Sales_data &);
std::ostream &operator<<(std::ostream &, const Sales_data &);
```

## 验收用例

| 场景 | 输入 | 期望 |
|---|---|---|
| 正常汇总 | 两条同 ISBN、一条不同 | 两行输出，金额降序 |
| 空文件 | 0 字节 | stdout `no data`，退出码 0 |
| 坏行 | 一行 `X abc 9.9` | 该行跳过，stderr `skipped 1 lines` |
| 重复 ISBN 大小写 | `abc` 与 `ABC` | 视为不同 ISBN（本题不做大小写折叠） |
| 输出到文件 | `-o out.txt` | 文件内容与 stdout 一致 |
| 除零边界 | 数量为 0 | 该行按坏行处理 |

## 验收清单

- [ ] `-Wall -Wextra -Werror` 零警告
- [ ] ASan/UBSan 下跑完全部用例无报错
- [ ] `tests/` 至少 8 条断言，覆盖上表 6 个场景
- [ ] 能讲清 `operator>>` 返回 `istream&` 的原因，以及为什么它是友元
- [ ] 空文件、坏行、打不开文件三种情况都不会崩溃
- [ ] 不看代码能重写 `Sales_data::operator+=` 与排序比较器

## 提示（先别看）

??? tip "卡住再看"
    - 按行读：`std::getline`，再包一个 `std::istringstream` 逐字段解析；`ss >> isbn >> units >> price` 失败就说明这行坏。
    - 汇总的两种写法：`std::map<std::string, Sales_data>` 直接累加；或 `vector` 收集后 `sort` + 相邻合并。前者代码短，后者更接近「先收集再处理」的批处理思路。
    - 排序比较器写成 lambda：先比 `revenue()` 降序，再比 `isbn()` 升序。
    - 输出两位小数：`std::fixed << std::setprecision(2)`，注意它会**一直生效**，影响后续输出。
