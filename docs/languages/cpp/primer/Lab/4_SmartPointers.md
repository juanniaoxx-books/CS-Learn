---
title: Lab 4 · 迷你智能指针
---

!!! tip "Lab 4 · 迷你智能指针"
    **覆盖 §12–§13 ｜ 建议 8–10h ｜ 难度 ★★★**

    自己实现 `SharedPtr<T>` 与 `UniquePtr<T>`：引用计数、移动语义、异常安全。做完再回头看 `std::shared_ptr` 的接口，会清楚每个函数在解决什么问题。

## 目标

- 理解「控制块」为什么要单独分配，以及计数在什么时候增减
- 用移动语义实现独占所有权，理解为什么 `UniquePtr` 不能拷贝
- 用 ASan 证明：没有 double free、没有泄漏、析构次数正确

## 需求（必做）

1. `UniquePtr<T>`：
   - 独占所有权；**禁止拷贝**，只允许移动；
   - `T *get() const`、`T &operator*() const`、`T *operator->() const`、`explicit operator bool()`；
   - `T *release()`、`void reset(T *p = nullptr)`；
   - 析构时 `delete` 所管理对象；支持自定义删除器（函数对象）。
2. `SharedPtr<T>`：
   - 控制块保存引用计数（和删除器）；拷贝时计数 +1，析构时 −1，归零则删除对象；
   - `long use_count() const`、`bool unique() const`、`T *get()`、`operator*`、`operator->`、`operator bool`；
   - `reset()`、`reset(T *p)`；支持从裸指针构造（用 `explicit`）；
   - 拷贝赋值要能正确处理自赋值与「最后一个引用」。
3. 工厂函数 `make_shared_ptr<T>(args...)`：只分配一次（对象与控制块放一起即可，也可以分开，但要在笔记里说明取舍）。
4. 所有资源操作在异常下安全（构造过程中抛异常不泄漏）。

## 进阶（选做）

- `WeakPtr<T>`：不增加强引用计数，`lock()` 返回 `SharedPtr`，用来打破循环引用。
- 用 `SharedPtr` 构造一个循环引用的小例子（A 持有 B，B 持有 A），观察泄漏；再用 `WeakPtr` 修好。
- `SharedPtr<T[]>` 的数组特化（析构用 `delete[]`）。
- 把删除器做成模板参数，对比「类型擦除」的写法。

## 接口建议

```cpp
template <typename T>
class SharedPtr {
public:
    SharedPtr() noexcept;
    explicit SharedPtr(T *p);
    SharedPtr(const SharedPtr &);
    SharedPtr(SharedPtr &&) noexcept;
    SharedPtr &operator=(const SharedPtr &);
    SharedPtr &operator=(SharedPtr &&) noexcept;
    ~SharedPtr();

    T *get() const noexcept;
    T &operator*() const;
    T *operator->() const;
    explicit operator bool() const noexcept;
    long use_count() const noexcept;
    bool unique() const noexcept;
    void reset(T *p = nullptr);

private:
    T *ptr_ = nullptr;
    long *count_ = nullptr;   // 控制块（这里简化成计数）
};
```

## 验收用例

| 场景 | 期望 |
|---|---|
| 拷贝 `SharedPtr` 3 次 | `use_count() == 4`；析构后计数递减 |
| 最后一个引用析构 | 对象析构函数恰好调用 1 次 |
| 自赋值 `p = p;` | 计数不变，不崩溃 |
| `reset()` 到空 | 对象被删除，`use_count` 归零 |
| 移动 `UniquePtr` | 源变空，目标持有对象 |
| 循环引用（进阶） | ASan 报泄漏；用 `WeakPtr` 修复后无泄漏 |

## 验收清单

- [ ] `-Wall -Wextra -Werror` 零警告，ASan/UBSan 干净
- [ ] 用「计数型对象」验证构造/析构次数完全正确
- [ ] 能画出 `SharedPtr` 拷贝后两个对象共享控制块的内存图
- [ ] 能解释 `UniquePtr` 为什么不能拷贝，以及 `std::move` 在这里做了什么
- [ ] 能讲清循环引用为什么会泄漏（用你自己的例子）

## 提示（先别看）

??? tip "卡住再看"
    - 控制块里放 `long count` 和（可选）删除器；拷贝构造把 `count` 加一，析构减一、到 0 时 `delete ptr` 再 `delete count`。
    - 拷贝赋值最稳的写法：先构造临时对象（`SharedPtr tmp(rhs)`），再 `swap` 三个成员，最后让临时对象析构时减计数。
    - `UniquePtr` 的移动构造要把源的指针置空，否则两个对象都会 `delete`。
    - 异常安全：`SharedPtr(T *p)` 里如果分配控制块抛异常，要 `delete p`。
