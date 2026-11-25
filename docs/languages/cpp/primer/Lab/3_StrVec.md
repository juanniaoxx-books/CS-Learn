---
title: Lab 3 · StrVec：手写动态数组
---

!!! tip "Lab 3 · StrVec：手写动态数组"
    **覆盖 §12–§13 ｜ 建议 8–10h ｜ 难度 ★★★**

    不借助 `std::vector`，用 `allocator` 从零实现一个只能存 `std::string` 的可变长数组，把「拷贝控制 + 异常安全 + 移动」一次练透。对照 §13.5。

## 目标

- 亲手写一遍「分配 → 构造 → 扩容 → 析构 → 释放」的完整生命周期
- 三/五法则不是背出来的：每个函数都有对应的测试
- 异常发生时既不泄漏也不留半成品

## 需求（必做）

1. 用 `std::allocator<std::string>` 管理内存，**不用** `new[]` / `delete[]`。
2. 以下接口全部实现：

```cpp
class StrVec {
public:
    StrVec();
    StrVec(std::initializer_list<std::string>);
    StrVec(const StrVec &);                 // 拷贝构造
    StrVec &operator=(const StrVec &);      // 拷贝赋值（强异常安全）
    StrVec(StrVec &&) noexcept;             // 移动构造
    StrVec &operator=(StrVec &&) noexcept;  // 移动赋值
    ~StrVec();

    void push_back(const std::string &);
    void push_back(std::string &&);

    std::size_t size() const;
    std::size_t capacity() const;
    bool empty() const;

    std::string *begin() const;
    std::string *end() const;

    void reserve(std::size_t);
    void resize(std::size_t);
    void resize(std::size_t, const std::string &);
};
```

3. `push_back` 扩容策略自定（建议 1.5× 或 2×），但要能讲清为什么不能每次 +1。
4. 拷贝赋值用 **copy-and-swap**；移动后源对象必须是「可析构、可赋值」状态。
5. 自赋值 `v = v;` 安全。

## 进阶（选做）

- 写第二版：用 `new[]` + `delete[]`，对比两版在异常安全与代码量上的差别。
- 加 `insert` / `erase`（返回迭代器），自己处理失效。
- 用一个「构造会抛异常」的元素类型做压力测试，证明扩容过程中不泄漏、不破坏原数据。

## 验收用例

| 场景 | 期望 |
|---|---|
| 拷贝后修改副本 | 原对象不变（深拷贝） |
| 自赋值 | 状态不变、不崩溃 |
| 移动后 | 源对象 `size()==0`，可再次 `push_back` |
| 扩容失败（构造抛出） | 原对象内容不变、无泄漏 |
| 从空对象移动 | 目标为空，不崩溃 |
| 1000 次 `push_back` | 容量按策略增长，`size()` 正确 |

## 验收清单

- [ ] `-Wall -Wextra -Werror` 零警告，ASan/UBSan 干净
- [ ] `tests/` 覆盖上表 6 个场景，含一个异常安全测试
- [ ] 能讲清 `first_free` / `cap` 两个指针的作用与关系
- [ ] 能讲清 copy-and-swap 为什么能保证强异常安全
- [ ] 移动构造/移动赋值都标了 `noexcept`，并能解释为什么重要
- [ ] 不看代码能重写 `reallocate` 与 `push_back`

## 提示（先别看）

??? tip "卡住再看"
    - 三个指针：`elements`（首元素）、`first_free`（第一个未构造）、`cap`（容量末尾）。`size = first_free - elements`，`capacity = cap - elements`。
    - `reallocate` 的顺序：先按新容量 `allocate`，把旧元素**移动构造**到新内存，再逆序 `destroy` 旧元素，最后 `deallocate` 旧内存。
    - 拷贝赋值最省心的写法：先拷贝一份实参的临时对象，再 `swap` 三个指针。
    - 异常安全的关键：扩容时新内存分配失败要在 `catch` 里清理已构造的元素；保证「要么全成功，要么原对象不变」。
