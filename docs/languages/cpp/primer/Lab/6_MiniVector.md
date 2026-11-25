---
title: Lab 6 · 泛型 MiniVector + 算法
---

!!! tip "Lab 6 · 泛型 MiniVector + 算法"
    **覆盖 §9–§10、§16 ｜ 建议 10–12h ｜ 难度 ★★★★**

    把 Lab 3 的 StrVec 泛型化：写 `template <typename T> class MiniVector`，让它带随机访问迭代器、能被 `std::sort` 使用，并自己实现几个算法模板。最后练一次模板特例化。

## 目标

- 模板类 + 迭代器 + 分配器三件套能自己拼起来
- 用 `std::is_*` 与 `std::enable_if` 做一点约束/分派
- 亲手写一次函数模板与类模板的全特化、偏特化，明白它们和重载的区别

## 需求（必做）

1. `template <typename T> class MiniVector`：
   - 构造：默认、`initializer_list`、`count, value`；拷贝/移动构造、拷贝/移动赋值、析构；
   - `push_back(const T&)`、`push_back(T&&)`、`emplace_back(args...)`；
   - `size / capacity / empty / reserve / resize / clear`；
   - `T& operator[](size_t)` 与 `const T& operator[](size_t) const`；
   - `begin/end` 返回 `T*`（随机访问迭代器）。
2. 算法（自己写模板，不要直接调 std 的）：
   - `my_find(begin, end, value)`、`my_find_if`、`my_count`、`my_accumulate`；
   - `my_copy` 与 `my_for_each`。
3. 把 `std::sort` 用在 `MiniVector<int>` 与 `MiniVector<std::string>` 上，验证迭代器满足随机访问。
4. 用 `std::is_trivially_copyable` + `std::enable_if` 给 `reserve` 写一个「可平凡拷贝时走 `memcpy`」的小优化（选一条路径即可，要能讲清为什么安全）。

## 进阶（选做）

- 写一个 `template <typename T> struct DefaultLess`，对 `const char *` 做全特化（用 `strcmp`），并让 `my_sort` 默认用它。
- 给 `MiniVector` 加 `insert`、`erase`，返回迭代器；用 `std::distance` / `std::advance` 写测试。
- 写一个 traits 类 `is_mini_vector`，并偏特化 `is_mini_vector<MiniVector<T>>` 为 `true_type`。
- 和 `std::vector` 对比：同一组操作的时间与内存占用。

## 接口建议

```cpp
template <typename T>
class MiniVector {
public:
    using iterator = T *;
    using const_iterator = const T *;

    MiniVector();
    explicit MiniVector(std::size_t n);
    MiniVector(std::size_t n, const T &value);
    MiniVector(std::initializer_list<T> il);
    MiniVector(const MiniVector &);
    MiniVector(MiniVector &&) noexcept;
    MiniVector &operator=(const MiniVector &);
    MiniVector &operator=(MiniVector &&) noexcept;
    ~MiniVector();

    void push_back(const T &);
    void push_back(T &&);
    template <typename... Args> void emplace_back(Args &&...args);

    std::size_t size() const;
    std::size_t capacity() const;
    bool empty() const;
    void reserve(std::size_t);
    void resize(std::size_t);

    T &operator[](std::size_t);
    const T &operator[](std::size_t) const;

    iterator begin();
    iterator end();
    const_iterator begin() const;
    const_iterator end() const;
};
```

## 验收用例

| 场景 | 期望 |
|---|---|
| `MiniVector<std::string>` 存 10 个词并 `std::sort` | 字典序正确 |
| 拷贝后改副本 | 原对象不变 |
| 移动后源对象 | 可再次使用（`push_back` 不崩溃） |
| `emplace_back` 传构造参数 | 元素正确构造，ASan 无泄漏 |
| 迭代器用到 `std::distance` | 结果等于 `size()` |
| 特例化 `DefaultLess<const char*>` | 按内容比较，而不是按地址 |

## 验收清单

- [ ] `-Wall -Wextra -Werror` 零警告，ASan/UBSan 干净
- [ ] 用 `int`、`std::string`、一个自定义结构体各测一遍
- [ ] 能讲清为什么模板的实现必须放在头文件里
- [ ] 能讲清函数模板全特化与普通函数重载的区别（调用优先级）
- [ ] 能讲清 `enable_if` 那一行在做什么（失败替换不是错误）

## 提示（先别看）

??? tip "卡住再看"
    - 先让 `MiniVector<int>` 跑通最小闭环：`push_back` + `size` + 下标 + 析构；再泛化。
    - 迭代器直接用裸指针，天然满足随机访问；`std::sort` 需要 `begin/end` 返回可比较、可相减的迭代器。
    - 拷贝赋值继续用 copy-and-swap；移动后把源对象还原成「空但可用」状态。
    - 模板函数放在头文件里；特例化写在调用点之前，否则可能用不到你的特例化版本。
