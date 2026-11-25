---
title: 字节跳动 · C++ 基础与 STL
---

# 字节跳动 · C++ 基础与 STL

> 题量 6 ｜ 新特性 + 生命周期 + 编译期多态，追问会一路问到「代价是什么」。

## 本模块怎么考

字节很少问「STL 某个函数的签名」，更常让你解释一段代码为什么编译失败/为什么有性能问题：转发引用为什么吸走了拷贝构造、`string_view` 什么时候悬垂、`if constexpr` 和 SFINAE 的差别。回答时给出**最小可复现代码**和标准条款，比背特性列表有效。

## 题目

### 移动语义和完美转发：std::move 为什么没有移动任何东西？

**考察点**：值类别、引用折叠、`std::forward` 的条件转换。

**参考回答**：
1. `std::move(x)` 的实现就是 `static_cast<std::remove_reference_t<T>&&>(x)`，它只做一次到右值引用的**类型转换**，真正的「移动」发生在移动构造/移动赋值里。对 `const T` 调用 `std::move` 得到 `const T&&`，匹配不到普通移动构造，会退化成拷贝。
2. 引用折叠规则：`& + & = &`、`& + && = &`、`&& + && = &&`。模板参数 `T&&` 只有在**发生类型推导**时才是转发引用；如果函数参数写死成 `std::string&&`，它就只是右值引用。
3. 转发引用会把实参的值类别编码进 `T`：传左值时 `T = U&`，折叠后参数类型是 `U&`；传右值时 `T = U`，参数类型是 `U&&`。但函数体内具名参数永远是左值，所以必须 `std::forward<T>(arg)` 才能把右值性继续传下去。
4. 典型用途：`make_unique`、`vector::emplace_back`、包装器/工厂。典型坑：模板构造函数 `template<class T> Wrapper(T&&)` 会抢走拷贝构造（传非 const 左值时比 `Wrapper(const Wrapper&)` 更匹配），要用 `enable_if`/`requires` 排除自身类型。
5. 移动后对象处于「有效但未指定」状态，只能析构或重新赋值；移动构造/赋值应标 `noexcept`，否则 `vector` 扩容会退回拷贝。`return std::move(local)` 还会阻止 NRVO，是负优化。

```cpp
template <class T, class... Args>
std::unique_ptr<T> make_unique(Args&&... args) {          // 转发引用
    return std::unique_ptr<T>(new T(std::forward<Args>(args)...));
}

void sink(std::string&& s);        // 右值引用，不是转发引用
template <class T> void relay(T&& v) {
    sink(std::forward<T>(v));      // 不加 forward，右值实参在函数内是左值
}
```

**追问方向**：
- 转发引用和右值引用的区别？`auto&&` 是什么？
- 为什么移动构造函数要标 `noexcept`？
- 什么情况下 `std::move` 反而会变慢？（阻止 RVO、对 const 对象、对 trivial 类型）

**来源标记**：字节跳动 面经

### unique_ptr、shared_ptr、weak_ptr 的底层差别是什么？make_shared 有什么代价？

**考察点**：控制块布局、引用计数语义、以及各指针的开销。

**参考回答**：
1. `unique_ptr` 默认删除器是空类，借助空基类优化，大小就是一个裸指针，解引用无额外开销；删除器有状态时大小增加，且删除器类型是 `unique_ptr` 类型的一部分。`unique_ptr<T[]>` 用 `delete[]`，C++14 起有 `make_unique`。
2. `shared_ptr` 是两个指针：对象指针 + 控制块指针。控制块里有强计数、弱计数、删除器、分配器，以及 `_M_dispose`/`_M_destroy` 两个虚函数入口。强计数归零时销毁对象，弱计数归零时才释放控制块本身。
3. 计数是原子操作（libstdc++ 用 `_Atomic_word` + `__atomic_*` 内建），所以**不同 shared_ptr 实例**并发拷贝/析构是安全的；但同一个 `shared_ptr` 对象的并发读写是数据竞争，需要 `std::atomic<std::shared_ptr>`（C++20）或加锁。对象本身的访问也不受保护。
4. `make_shared` 把对象和控制块放在**一次分配**里，少一次 `new`、缓存更友好；代价是只要有 `weak_ptr` 存活，对象那块内存就不能释放（因为和控制块同块）。`shared_ptr<T>(new T)` 是两次分配，异常路径也更啰嗦。
5. `weak_ptr` 不增加强计数，`lock()` 会原子地「检查强计数 > 0 并加一」，失败返回空；`enable_shared_from_this` 内部持有一个 `weak_ptr`，所以对象必须已经由 `shared_ptr` 管理才能用。
6. C++17 支持 `shared_ptr<T[]>`，C++20 有 `make_shared<T[]>` 和 `std::atomic<std::shared_ptr<T>>`；别名构造函数 `shared_ptr<T>(sp, ptr)` 共享控制块但指向子对象，常用于成员指针。

**追问方向**：
- 两个 `shared_ptr` 从同一个裸指针构造会发生什么？（两个控制块，double free）
- `make_shared` 的对象内存什么时候释放？
- 为什么 `shared_ptr` 传参一般用 `const&`？按值传什么时候合理？

**来源标记**：字节跳动 面经

### 你在项目里用过哪些 C++17/20 特性？各自有什么代价？

**考察点**：对新标准的实际掌握，而不是罗列特性名。

**参考回答**：
1. C++17 常用：structured bindings（`auto [k, v] = ...`，注意它引入的是副本/引用而不是新变量）、`if constexpr`（丢弃分支不实例化）、`std::string_view`（不拥有、不以 `\0` 结尾）、`std::optional/variant/any`、`inline` 变量（头文件定义全局常量）、折叠表达式、CTAD、`std::filesystem`。
2. C++20 常用：concepts/`requires`（约束报错清晰、重载选择可控）、ranges（惰性视图，组合性好但编译期开销和调试体验差）、协程（无栈、`promise_type`/`co_await`）、`std::span`（连续内存的非拥有视图）、`consteval/constinit`、三路比较 `<=>`、`std::format`、`std::jthread`（自带 stop_token）。
3. 代价要讲清楚：`string_view` 最容易悬垂——它不延长生命周期，函数返回 `string_view` 指向局部 `string` 就是 UB；ranges 的 view 组合可能产生悬垂（C++23 的 `borrowed_range` 约束就是为此）；协程有传染性，且调试栈不直观；modules 在构建系统上的支持仍不均衡。
4. 服务端升级还要考虑 ABI：libstdc++ 的 `_GLIBCXX_USE_CXX11_ABI`、不同编译器的 `std::string` 布局、第三方库是否用同一标准编译。跨 so 传递 STL 类型是经典坑。
5. 选择原则：能用 `string_view`/`span` 减少拷贝的地方优先用，但接口边界要写清楚生命周期；新特性先在非核心链路试点，避免为了用而用。

**追问方向**：
- `string_view` 作为函数参数什么时候不安全？
- concepts 相比 SFINAE 的优势是什么？编译期错误信息差别在哪？
- 协程适合替代线程池吗？它的调度成本到底省在哪？

**来源标记**：字节跳动 面经

### 临时对象的生命周期什么时候会被延长？range-for 里有哪些坑？

**考察点**：临时量物化、引用绑定与生命周期延长规则。

**参考回答**：
1. 把纯右值绑定到 `const T&` 或 `T&&` 的**局部引用**上，临时对象的生命周期延长到引用的生命周期；但绑定到函数参数、或者作为函数返回值时**不延长**（函数返回后临时对象已销毁）。
2. 类成员是引用时，用聚合初始化绑定临时对象**不会**延长：`struct S { const std::string& r; }; S s{std::string("x")};` 之后 `s.r` 立刻悬垂，因为临时对象在完整表达式结束时就销毁了。
3. range-for 的展开是 `auto&& __range = range-init;`，所以对返回临时容器的函数 `for (auto& x : make_vec())` 是安全的（`__range` 延长了临时容器）；但 `for (auto& x : get_vec().front().children)` 这类表达式如果 `front()` 返回引用、而临时容器已销毁，就会悬垂。
4. 更隐蔽的是 view 类：`for (auto c : make_string() | std::views::transform(...))` 在 C++20 里可能因为 view 不借用底层 range 而悬垂，C++23 用 `borrowed_range` 概念约束。
5. `auto&& x = f();` 也会延长临时对象；但 `auto x = f();` 是拷贝/移动，`auto& x = f();` 直接编译失败。`std::string_view sv = make_string();` 不延长任何东西，是最常见的悬垂来源。
6. 排查手段：ASan 的 `stack-use-after-scope` 能抓大部分；编译期用 `-Wdangling-reference`（GCC 13+）或 clang-tidy 的 `bugprone-dangling-handle`。

**追问方向**：
- 返回值优化（RVO/NRVO）和生命周期延长是什么关系？
- `auto`、`auto&`、`auto&&`、`const auto&` 分别什么时候用？
- 为什么标准库的 `std::make_tuple` 遇到引用要包 `std::ref`？

**来源标记**：字节跳动 面经

### SFINAE、if constexpr、concepts 三者分别解决什么问题？

**考察点**：模板约束的演进，以及各自的适用边界。

**参考回答**：
1. SFINAE 的核心是「替换失败不是错误」：模板参数替换阶段如果某个候选的函数签名非法，就从重载集里静默移除，而不是编译报错。经典写法是 `std::enable_if_t<cond, int> = 0` 或 `std::void_t` 检测成员是否存在（detection idiom）。
2. SFINAE 只作用于**立即上下文**：函数签名、模板参数、返回类型里的替换失败会被忽略；函数体内部的错误、或者实例化更深层模板时的错误，仍然是硬错误。所以它能做重载选择，但不能替代 `static_assert` 给出友好提示。
3. `if constexpr`（C++17）是编译期分支：条件为假的分支在模板实例化时被丢弃，不会实例化，因此可以写「这个类型没有 `size()` 就走另一条路」的代码。它不能用来做重载选择（函数还是一开始就选定了），但能让实现更集中。
4. concepts（C++20）把约束变成语言特性：`template <std::ranges::range R> requires ...`，重载排序按约束的偏序决定，错误信息直接指出「不满足哪个 concept」。它替代了大部分 `enable_if`，也让接口自文档化。
5. 选择：需要**选择不同重载**用 concepts（或 SFINAE 兼容老编译器）；需要在**一个函数体内按类型分支**用 `if constexpr`；需要给用户清晰报错用 `static_assert` + concept。
6. 编译期还有两个基础：两阶段名字查找要求依赖名显式写 `typename`/`template`；模板定义要放在头文件（或用显式实例化）否则链接期报未定义。

**追问方向**：
- 怎么检测一个类型是否有 `begin()`/`end()`？（`void_t` + `decltype`，或 C++20 `std::ranges::range`）
- `if constexpr` 丢弃的分支真的完全不编译吗？（不实例化，但语法和名字查找仍要合法，非依赖名会检查）
- 模板为什么不能分离编译？显式实例化怎么用？

**来源标记**：字节跳动 面经

### CRTP 和虚函数分别适合什么场景？CRTP 真的更快吗？

**考察点**：静态多态与动态多态的开销、可维护性权衡。

**参考回答**：
1. CRTP 的写法是 `template <class D> struct Base { void f() { static_cast<D*>(this)->impl(); } };`，基类在编译期知道派生类型，调用可以内联、无 vptr、无间接跳转。
2. 代价是**每个派生类型生成一份基类代码**，代码膨胀、编译变慢；而且不能在运行时存放异构对象（`vector<Base*>` 里放不同派生类做不到），也不能跨 so 做插件。
3. 虚函数多一个 vptr（8 字节）、一次间接调用，通常阻止内联；但现代编译器在 `final`、LTO、类型可确定时能做去虚化（devirtualization），实际差距没有想象中大。真正的性能差异常来自「虚函数导致无法内联的小函数」和「缓存局部性」。
4. CRTP 的典型用途：mixin（给类型加计数、序列化、比较运算符）、静态接口检查（在基类构造函数里 `static_assert(std::is_base_of_v<Base<D>, D>)`）、`enable_shared_from_this` 就是 CRTP。
5. 选择：编译期已知类型、追求零开销、需要内联 → CRTP；需要运行时多态、插件化、异构容器 → 虚函数；两者可以组合（CRTP 提供默认实现，虚函数做类型擦除边界）。
6. 注意 CRTP 的对象布局：基类子对象在派生类里，`static_cast<D*>(this)` 在单继承下是零开销；多继承/虚继承时同样有指针调整问题。

**追问方向**：
- CRTP 怎么在编译期检查派生类是否实现了某个接口？
- 虚函数调用到底慢在哪？为什么有时测不出差距？
- 类型擦除（`std::function`、`any`）和虚函数、CRTP 三者的关系？

**来源标记**：字节跳动 面经

返回 [字节跳动概览](index.md)。
