---
title: 从项目 0 中学到的内容
---

:::intro
**项目**：[🔗项目0-C++ Primer](../Project/P0.md) ｜ [🔗CMU15445-bootcamp](https://github.com/cmu-db/15445-bootcamp)
:::


## Bootcamp

### C++引用与移动语义
!!! note "引用与移动语义"
    [🔗C++Primer 13.6 Moving Objects(对象移动)]() 
=== "引用"
    > 引用: 为变量创建**别名**的方法，这些别名指向内存中的**同一份数据**。

    ```cpp
    // 一个接收 int 引用并将其加 3 的函数。
    void add_three(int &a) { a = a + 3; }

    int main() {
    // 看这个表达式。注意 b 的类型是 int&（int 引用），
    // 因为它是 a 的引用。这意味着 a 和 b 都指向同一份数据。
    // 你可以通过单 & 语法设置变量类型来声明引用。
    int a = 10;
    int &b = a;

    // 如前所述，如果我们尝试打印 b，会得到 10。
    std::cout << "b is " << b << std::endl;

    // 引用也可以传入函数。看函数 add_three，
    // 它接收一个 int 引用并将其加 3。如果我们对 a 调用这个函数，
    // 由于 a 是作为引用传入的，因此调用方上下文中 a 的值会改变。
    add_three(a);
    std::cout << "a is " << a << std::endl;

    return 0;
    }
    ```
=== "移动语义"
    > 允许在对象之间高效且优化地转移**数据所有权**.
    > 要理解移动语义必须先理解`左值(lvalue)和右值(rvalue)`
    
    !!! note "C++ primer"
        Every expression in C++ is either an rvalue (pronounced "are-value") or an lvalue (pronounced "ell-value"). Roughly speaking, when we use an object as an rvalue, we use the object's value. When we use an object as an lvalue, we use the object's identity. The lvalue can be used when an rvalue is required, but we cannot use an rvalue when an lvalue is required.
    
    - 左值的具体定义: 左值是指那些求值结果为对象或函数的表达式。一个表示对象的非常量左值可以作为赋值运算符的左侧运算对象
    - 右值的具体定义: 右值是指一种表达式，其结果是值而非值所在的位置

    ![](../images/P0_value_categories.svg)

    !!! tip "为什么要区分 lvalue / xvalue / prvalue"
        - `T&` 只能绑定 **lvalue**；`const T&` 三者都能绑；`T&&` 只能绑定 **xvalue / prvalue**。
        - `std::move(x)` 不是“移动”，而是把 `x` 转成 `T&&` 的 **xvalue**；它让移动构造/移动赋值有资格接管资源。
        - `{--std::move 会移动数据--}{++真正移动数据的是移动构造/移动赋值++}`——这是初学者最常见的误解。

    ```cpp
    std::vector<int> int_array = {1, 2, 3, 4};
    std::vector<int> stealing_ints = std::move(int_array);
    std::vector<int> &&rvalue_stealing_ints=std::move(stealing_ints);
    std::cout << "Printing from stealing_ints: " << stealing_ints[1] << std::endl;
    ```

    `std::vector<int> stealing_ints = std::move(int_array);` 这一步其实发生了两件事情

    - `std::move()` 把 `int_array` 转换为一个类型为 `std::vector<int>&&` 的**将亡值（xvalue）**
    ```cpp
    static_cast<std::vector<int>&&>(int_array)
    ```
    这一步**并不移动数据**,仅仅告诉编译器 "我要准备窃取int_array的资源了"

    - 然后在用这个**右值**去**移动构造** `stealing_ints`.此时`std::vector`的移动构造函数负责去窃取`int_array`
    内部的资源.

    `std::vector<int> &&rvalue_stealing_ints=std::move(stealing_ints);` 理解了上面再来看这一行就没啥问题了
    `std::move(stealing_ints)` 产生一个类型为 `std::vector<int>&&` 的**将亡值（xvalue）**，所以可以初始化 `std::vector<int>&&` 类型的引用。拆开看，它只是一个**引用**；既然是引用，自然不会移动数据。 

    从上面这个例子可以看出来`std::move()`本身并不移动构造/移动赋值,而仅仅做了一步类型转换,真正的移动构造/移动赋值发生在
    `=` 这一步,而非调用`std::move()`这一过程.

    ```cpp 
    // 接受右值引用作为参数的函数 它夺取传入vector的所有权并在末尾加上3,且打印vector中的值 
    void move_add_three_and_print(std::vector<int> &&vec) {
        std::vector<int> vec1 = std::move(vec); // 这一步会移交所有权(调用vector移动构造函数)
        vec1.push_back(3);
        for (const int &item : vec1) {
            std::cout << item << " ";
        }
        std::cout << "\n";
    }
    // 接收右值引用作为参数的函数 它将3追加到作为参数传入的vector末尾,并打印. 
    void add_three_and_print(std::vector<int> &&vec) {
        vec.push_back(3);
        for (const int &item : vec) {
            std::cout << item << " ";
        }
        std::cout << "\n";
    }
    std::vector<int> int_array2 = {1, 2, 3, 4};
    std::cout << "Calling move_add_three_and_print...\n";
    move_add_three_and_print(std::move(int_array2));
    // std::cout << int_array2[1] << std::endl; 思考一下这里为什么要注释?
    // ------ 注意区别 --------
    std::vector<int> int_array3 = {1, 2, 3, 4};
    std::cout << "Calling add_three_and_print...\n";
    add_three_and_print(std::move(int_array3));
    std::cout << "Printing from int_array3: " << int_array3[1] << std::endl;
    ```

    ```bash 
    Calling move_add_three_and_print...
    1 2 3 4 3
    Calling add_three_and_print...
    1 2 3 4 3
    Printing from int_array3: 2
    ```
=== "移动构造函数与移动赋值运算符"
    !!! note "C++ Primer"
        A typical move constructor ... will "**steal**" resources which another object owns remotely (e.g. a dynamically allocated array), by reassigning handles 
        (e.g. a pointer to a dynamically allocated array)

        "Like the copy constructor, the move constructor has an initial parameter 
        that is a reference to the class type. Differently from the copy constructor, 
        the reference parameter in the move constructor is an **rvalue reference**."

        The **move-assignment operator** ... destroys the old state of the left-hand operand.
    
    移动构造函数和移动赋值运算符是**类内部**实现的方法. 用于有效的将资源从一个对象移动到另一个对象,通常使用`std::move`. 这些方法接受另一个同类型的对象,并将其资源移动到调用该方法的实例中.

    ```cpp 
    class Person {
    public:
        Person() : age_(0), nicknames_({}), valid_(true) {}
        Person(uint32_t age, std::vector<std::string> &&nicknames)
            : age_(age), nicknames_(std::move(nicknames)), valid_(true) {}
        Person(Person &&person)
            : age_(person.age_), nicknames_(std::move(person.nicknames_)),
                valid_(true) {
            std::cout << "Calling the move constructor for class Person.\n";
            person.valid_ = false;
        }
        Person &operator=(Person &&other) {
            std::cout << "Calling the move assignment operator for class Person.\n";
            age_ = other.age_;
            nicknames_ = std::move(other.nicknames_);
            valid_ = true;
            other.valid_ = false;
            return *this;
        }
        Person(const Person &) = delete;
        Person &operator=(const Person &) = delete;
        uint32_t GetAge() { return age_; }
        std::string &GetNicknameAtI(size_t i) { return nicknames_[i]; }
        void PrintValid() {
            if (valid_) {
            std::cout << "Object is valid." << std::endl;
            } else {
            std::cout << "Object is invalid." << std::endl;
            }
        }
    private:
        uint32_t age_;
        std::vector<std::string> nicknames_;
        bool valid_;
    };
    ```
    逐行分析一下上面这个`person`类 

    ```cpp 
    Person() : age_(0), nicknames_({}), valid_(true) {} // 简简单单的构造函数

    // 这个构造函数接受一个 std::vector<std::string> &&的参数(右值),不会深拷贝 vector 实例
    Person(uint32_t age, std::vector<std::string> &&nicknames)
      : age_(age), nicknames_(std::move(nicknames)), valid_(true) {}
    ```

    **深拷贝** 复制对象的时候,把对象拥有的资源也复制一副,新对象拥有完全独立的资源.  

    **浅拷贝** 只复制指针/句柄，不复制指针指向的资源。两个对象共享同一块资源

    ```cpp 
    // Person类的移动构造函数
    Person(Person &&person)
        : age_(person.age_), nicknames_(std::move(person.nicknames_)),
            valid_(true) {
        std::cout << "Calling the move constructor for class Person.\n";
        // 被移动对象的有效性标记被设置为 false。
        person.valid_ = false;
    }
    ```
    ![](../images/P0_move_constructors.svg)

    ```cpp
    // Person 类的移动赋值运算符
    Person &operator=(Person &&other) {
        std::cout << "Calling the move assignment operator for class Person.\n";
        age_ = other.age_;
        nicknames_ = std::move(other.nicknames_);
        valid_ = true;

        // 被移动对象的有效性标记被设置为 false。
        other.valid_ = false;
        return *this;
    }
    ```

    ```cpp 
    // 显式删除拷贝构造函数与拷贝赋值运算符
    Person(const Person &other) = delete;
    Person &operator=(const Person &other) = delete;
    ```

    ```cpp 
    Person andy(15445, {"andy", "pavlo"});

    // 要将andy对象的内容移动到另一个对象,有如下几种方法
    // 1) 使用std::move(),这个方法会调用移动赋值运算符
    Person andy1;
    andy1 = std::move(andy); // 此时andy1有效的而andy不是有效对象

    // 2) 调用移动构造函数 
    Person andy2(std::move(andy1)); // 此时andy2是有效的而andy1不是有效对象
    
    // 删除拷贝运算符的结果
    Person andy3;
    andy3 = andy2;           // 错误：拷贝赋值被 delete
    Person andy4(andy2);     // 错误：拷贝构造被 delete
    ```

    ```bash 
    /Volumes/MAC Extern/Forever_Learn/Coding/CMU15445/bootcamp/src/move_constructors.cpp:133:11: error:
      overload resolution selected deleted operator '='
    133 |     andy3 = andy2;
        |     ~~~~~ ^ ~~~~~
    /Volumes/MAC Extern/Forever_Learn/Coding/CMU15445/bootcamp/src/move_constructors.cpp:74:11: note:
        candidate function has been explicitly deleted
    74 |   Person &operator=(const Person &) = delete;
        |           ^
    /Volumes/MAC Extern/Forever_Learn/Coding/CMU15445/bootcamp/src/move_constructors.cpp:60:11: note:
        candidate function not viable: expects an rvalue for 1st argument
    60 |   Person &operator=(Person &&other) {
        |           ^         ~~~~~~~~~~~~~~
    1 error generated.
    make[2]: *** [CMakeFiles/move_constructors.dir/src/move_constructors.cpp.o] Error 1
    make[1]: *** [CMakeFiles/move_constructors.dir/all] Error 2
    make: *** [all] Error 2
    ```
### C++模板
!!! note "C++模板"
    C++ 模板是一种**编译期泛型编程机制**，它让函数或类以类型（或非类型值、模板本身）作为参数，在使用时由编译器根据实参自动推导并实例化出具体代码，从而在保持静态类型安全和零运行时开销的前提下实现“一份代码适配多种类型”的复用；它分为函数模板和类模板（以及可变参数模板、模板特化等），但**代价是模板定义通常必须放在头文件、编译错误信息冗长、可能造成代码膨胀，且实例化发生在编译期而非运行期**

    [🔗C++Primer 16 Templates and generic programming]()

=== "C++模板函数" 

    ```cpp 
    // 基本的模板函数，用于将两个数相加
    template <typename T> T add(T a, T b) { return a + b;}
    // 可以通过模板函数传入多个类型名
    template<typename T, typename U> 
    void print_two_values(T a, U b) {
    std::cout << a << " and " << b << std::endl;
    }
    ``` 

    ```cpp 
    // 主模板
    template <typename T> void print_msg() { std::cout << "Hello world!\n"; }

    // 对float的特化函数
    template <> void print_msg<float>() {
        std::cout << "print_msg called with float type!\n";
    }
    ```

    - ⚠️ 特化函数必须位于主模板之后,且主模板必须先声明.
    - ⚠️ 函数模板只能**全特化, 不能偏特化**
    ```cpp 
    // 错误：函数模板不能偏特化（这里只是“试图”偏特化，编译器会拒绝）
    template <typename T>
    void print_msg<std::vector<T>>() { /* ... */ }
    ```

    - ⚠️ **特化不是重载**：特化与主模板共享同一个名字和签名，只是对特定类型提供不同实现；重载则是**不同的函数**（参数列表不同）。

    ```cpp
    std::cout << "Printing add<int>(3, 5): " << add<int>(3, 5) << std::endl;
    std::cout << "Printing add<float>(2.8, 3.7): " << add<float>(2.8, 3.7) << std::endl;
    std::cout << "Printing add(3, 5): " << add(3, 5) << std::endl;
    ```
    
    - ⚠️ 函数模板一直支持实参推导；类模板从 C++17 起支持 CTAD（类模板实参推导）。对 C++ 初学者来说，不建议依赖 CTAD 写过于简短的代码。
=== "C++模板类"

    ```cpp 
    // 基本的模板类,存储一个模板类型的元素,并在调用 print 函数时打印它
    template<typename T>
    class Foo {
    public:
        Foo(T var) : var_(var) {}
        void print() {
        std::cout << var_ << std::endl;
        }
    private:
        T var_;
    };

    // 同理模板类也可以传入复数个类型名
    template<typename T, typename U> 
    class Foo2 {
    public:
        Foo2(T var1, U var2) 
        : var1_(var1)
        , var2_(var2) {}
        void print() {
        std::cout << var1_ << " and " << var2_ << std::endl;
        }
    private:
        T var1_;
        U var2_;
    };

    // 也可以特化模板类 
    template<typename T>
    class FooSpecial {
    public:
        FooSpecial(T var) : var_(var) {}
        void print() {
        std::cout << var_ << std::endl;
        }
    private:
        T var_;
    };

    // 特化的模板类, 针对 float 类型转化
    template<>
    class FooSpecial<float> {
    public:
        FooSpecial(float var) : var_(var) {}
        void print() {
        std::cout << "hello float! " << var_ << std::endl;
        }
    private:
        float var_;
    };

    // 模板参数不一定是类型，也可以是值！
    template<int T>
    class Bar {
    public: 
        Bar() {}
        void print_int() {
        std::cout << "print int: " << T << std::endl;
        }
    };
    // 标准库里面 std::array<int, 5> a;  5 就是非类型模板参数
    ```
### 杂项
=== "🌟 C++ 包装类"
    !!! note "C++ 包装类"
        C++ 包装类是一种管理资源的类。资源可以是内存、文件套接字或网络连接.通常使用[RAII(Resource Acquisition is Initialization, 资源获取初始化)](./RAII.md).
    
    !!! note "RAII"
        这是一个极其强大的概念，却有一个非常糟糕的名字；这或许也是 C++ 开发者转向其他语言后最怀念的东西之一。一直有人在尝试把这个概念改名为“作用域绑定资源管理”（Scope-Bound Resource Management），不过似乎还没有流行起来。

        当我们说“资源”时，指的不只是内存——还可能是文件句柄、网络套接字、数据库句柄、GDI 对象……简而言之，就是那些供应有限、因此我们需要能够控制其使用的东西。“作用域绑定”这一方面意味着：**对象的生命周期绑定到变量的作用域，所以当变量离开作用域时，析构函数就会释放资源**。这样做的一个非常有用的性质是，它能带来更好的异常安全性。例如，对比下面这段：

        ```cpp
        RawResourceHandle* handle=createNewResource();
        handle->performInvalidOperation();  // 糟糕，抛出异常
        ...
        deleteResource(handle); // 哎呀，这里永远不会被调用，所以资源泄漏了
        ```

        以及使用 RAII 的版本：

        ```cpp
        class ManagedResourceHandle {
        public:
        ManagedResourceHandle(RawResourceHandle* rawHandle_) : rawHandle(rawHandle_) {};
        ~ManagedResourceHandle() {delete rawHandle; }
        ... // 省略了 operator* 等
        private:
        RawResourceHandle* rawHandle;
        };

        ManagedResourceHandle handle(createNewResource());
        handle.performInvalidOperation();   // 对象不是指针，用 . 调用
        ```

        在后一种情况下，当异常被抛出、栈开始展开时，局部变量会被销毁，这就确保我们的资源被清理掉，不会泄漏。

        [翻译自: stackoverflow What is meant by Resource Acquisition is Initialization](https://stackoverflow.com/questions/2321511/what-is-meant-by-resource-acquisition-is-initialization-raii)
    

    ```cpp 
    class IntPtrManager {
    public:
        // ....
    private:
        int *ptr_;
    };  // 注意类定义末尾的分号
    ```
    `IntPtrManager`类是一个管理 `int*`的包装类. 管理通过指针`ptr_`访问的动态内存.

    ```cpp 
    IntPtrManager() {
        ptr_ = new int; // 堆上分配一个 sizeof(int) 大小的内存,并返回首地址给ptr_,此时内存的值是未初始化的垃圾值
        *ptr_  = 0; // 初始化ptr_指向的那块sizeof(int)大小内存值为0
    }

    IntPtrManager(int val) {
        ptr_ = new int;
        *ptr_ = val; // 初始化ptr_指向的那块sizeof(int)大小内存值为 val
    }
    ```
    包装类的所有构造函数都应该 **初始化** 一个资源,这意味着分配我们正在管理的内存.

    ```cpp 
    ~IntPtrManager() {
        if (ptr_) delete ptr_; // 由于在移动构造函数通过将ptr_设置为nullptr来标记对象无效,从而析构函数要考虑这一点.
    }
    ```
    包装类的析构函数必须销毁其正在管理的资源,此处为指针.

    ```cpp 
    IntPtrManager(IntPtrManager &&other) {
        ptr_ = other.ptr_;
        other.ptr_ = nullptr; // 通过将ptr_设置为nullptr来标记对象无效
    }
    IntPtrManager &operator=(IntPtrManager &&other) {
        if (ptr_ == other.ptr_) {
            return *this;
        }
        if (ptr_) {
            delete ptr_;
        }
        ptr_ = other.ptr_;
        other.ptr_ = nullptr;
        return *this;
    }
    IntPtrManager(const IntPtrManager &) = delete;
    IntPtrManager &operator=(const IntPtrManager &) = delete;
    ```
    根据 RAII 技术的原则，**包装类对象不应可拷贝，因为一个对象应该管理一个资源**.因此，拷贝赋值运算符和拷贝构造函数从这个类中被删除.然而，这个类仍然可以从不同的左值/所有者移动，并具有移动构造函数和移动赋值运算符.包装类禁止拷贝的另一个原因是因为它们在析构函数中销毁资源，**如果两个对象管理同一个资源，就有重复删除资源的风险**.

=== "C++ 风格迭代器"

    ```cpp 
    struct Node {
    Node(int val) : next_(nullptr), prev_(nullptr), value_(val) {}
    Node *next_, *prev_;
    int value_;
    }; // 构造一个双向链表的节点
    ```

    ```cpp 
    // C++ 风格的 双向链表(DLL)迭代器
    class DLLIterator {
    public:
        explicit DLLIterator(Node* head) : curr_(head) {}

        // 前缀递增：++iter
        DLLIterator& operator++() {
            curr_ = curr_->next_;
            return *this;
        }
        // 后缀递增：iter++
        DLLIterator operator++(int) {
            DLLIterator temp = *this;
            ++*this;
            return temp;
        }
        bool operator==(const DLLIterator &itr) const {
            return curr_ == itr.curr_;
        }
        bool operator!=(const DLLIterator &itr) const {
            return curr_ != itr.curr_;
        }
        // 解引用：*iter（const 成员函数，不修改迭代器本身）
        int operator*() const {
            return curr_->value_;
        }

    private:
        Node* curr_;   // 指向当前节点
    };
    ```

    ```cpp 
    // 使用上面的迭代器实现的双向链表类
    class DLL {
    public:
        DLL() : head_(nullptr), size_(0) {}
        ~DLL() { /* 释放所有节点 */ }
        void InsertAtHead(int val);   // 头插法

        // Begin() 返回指向头部的迭代器
        DLLIterator Begin() { return DLLIterator(head_); }
        // End() 是“尾后”哨兵；这里用 nullptr 表示
        DLLIterator End() { return DLLIterator(nullptr); }

    private:
        Node *head_{nullptr};
        size_t size_;
    };
    ```
=== "C++ 命名空间"
    !!! note "命名空间"
        命名函数为标识符（函数、类型、变量等）提供作用域。将代码组织成逻辑分组，例如一个库可以放在一个命名空间中。防止不同标识符之间的命名冲突。C++ 标准库使用 std 命名空间，因此常见写法是 std::cout

    ```cpp
    namespace ABC {
        void spam(int a) {
            std::cout << "Hello from ABC::spam: " << a << std::endl;
        }
    }

    // 调用方法
    ABC::spam(2); // Hello from ABC::spam: 2

    // 嵌套命名空间
    namespace ABC {
    namespace DEF {
        void bar(float a) {
        std::cout << "Hello from ABC::DEF::bar: " << a << std::endl;
        }
    }
    }
    // 调用方法
    ABC::DEF::bar(4.45);
    ```

    ```cpp 
    // using 关键字
    using namespace B; 
    foo(440); // B::foo(440)
    peloton(721); // B::peloton(721)
    ```

    ⚠️直接使用`using`引入整个命名空间很可能导致命名冲突

    ```cpp 
    // 更推荐精确的单独引入某人成员
    using C::eggs;
    eggs(990); // C::eggs(990)
    ```
### C++(STL)标准库容器
[C++ Containers library](./Containers_Library.md)
!!! note "Standard Template Library 标准模板库"
    STL（Standard Template Library，标准模板库）是 C++ 标准库的核心组成部分，基于**泛型编程**与**模板**机制，提供了一套通用的数据结构与算法组件，主要包括**容器**（如 `vector`、`list`、`map`、`unordered_map`）、**迭代器**、**算法**（如排序、查找）、**函数对象**以及**容器适配器**（如 `stack`、`queue`）等；它通过迭代器将容器与算法解耦，使同一算法能够作用于多种容器，从而在保证性能与类型安全的同时大幅提升代码的复用性和开发效率。
=== "vector" 
    !!! note "std::vector 动态数组容器"
        `std::vector` 是 C++ 标准库中的**顺序容器**，本质上是**能够自动管理内存、可动态调整大小的连续数组**；它支持 **O(1) 随机访问**，在尾部插入/删除元素的**均摊时间复杂度为 O(1)**，而在中间或头部插入/删除通常为 **O(n)**，并会在容量不足时自动重新分配更大的连续内存（可通过 `capacity()` 与 `reserve()` 管理容量）；由于元素连续存储，可通过 `data()` 获取底层数组指针，但**扩容等操作可能导致迭代器、指针和引用失效**，因此 `std::vector` 通常是需要连续存储与随机访问时的默认首选顺序容器。

    ```cpp 
    // 类似于数组的使用
    void print_int_vector(const std::vector<int> &vec) {
        for (const int &elem : vec) {
            std::cout << elem << " ";
        }
        std::cout << "\n";
    }   
    ```

    💭 (C++11)引入范围for循环(range-based for loop) 

    ```cpp
    for ( declaration : range-expression )
    statement
    ```

    ```cpp 
    std::vector<Point> point_vector; // 声明一个Point vector
    std::vector<int> int_vector = {0, 1, 2, 3, 4, 5, 6}; // 支持列表初始化
    point_vector.push_back(Point(35, 36)); // 使用 push_back 在 vector 末尾添加
    point_vector.emplace_back(37, 38);      // 使用 emplace_back 在 vector 末尾添加
    ```

    !!! abstract "push_back VS emplace_back"
        `push_back` 和 `emplace_back` 都是 `std::vector`（以及 `std::deque`、`std::list`、`std::string` 等序列容器）在**尾部添加元素**的成员函数，核心区别在于**构造方式**：

        - `push_back` 接收一个**已构造好的对象**（或可隐式转换为元素类型的值），先构造临时对象再移动/拷贝进容器
        - `emplace_back` 接收**构造参数**，直接在容器尾部内存上**原地构造**（perfect forwarding + placement new），从而**省去一次临时对象的构造与移动/拷贝**。
        
        所以一般来说 `emplace_back()` 会快一点；但如果传入的是**已存在的对象**，它仍会调用移动/拷贝构造，不一定更快，而且对 explicit 构造函数更“宽松”，要小心误用。

    ```cpp 
    // 遍历vector有许多种方法
    // 1) 类似于数组使用下标索引 ⚠️使用无符号(size_t) 类型是良好的实践原则.
    for (size_t i = 0; i < point_vector.size(); ++i) {
        point_vector[i].PrintPoint();
    }

    // 2) 使用范围for循环
    for (Point &item : point_vector) { item.SetY(445); }

    // 2.1) 在使用范围 for 循环时，如果只是遍历建议使用 const
    //      const 引用不能调用非 const 成员函数（例如 SetY），只读就用 GetX/GetY
    for (const Point &item : point_vector) { std::cout << item.GetX() << " "; }

    // 3) 使用迭代器
    for (auto it = point_vector.begin(); it != point_vector.end(); ++it) {
        it->PrintPoint();
    }

    // 4) 使用反向迭代器
    for (auto rit = point_vector.rbegin(); rit != point_vector.rend(); ++rit) {
        rit->PrintPoint();
    }

    // 5) 标准算法遍历
    std::for_each(point_vector.begin(), point_vector.end(),
                        [](Point& p) { p.SetY(445); });

    // *6) C++20可以使用ranges
    std::ranges::for_each(point_vector, [](Point& p) { p.SetY(445); });
    ```

    ```cpp 
    // 删除 vector 中的元素
    int_vector.erase(int_vector.begin() + 2); // 相当于删除int_vector[2]
    int_vector.erase(int_vector.begin() + 1, int_vector.end()); // 相当于删除 int_vector[1] ~ 最后一个元素
    // 使用 algorithm.h 库中的 std::remove_if 函数
    auto new_end_it = std::remove_if(
        point_vector.begin(),
        point_vector.end(),
        [](const Point& point) { return point.GetX() == 37; }
    );

    point_vector.erase(new_end_it, point_vector.end());
    // 可以简化为
    point_vector.erase(
        std::remove_if(point_vector.begin(), point_vector.end(),
                        [](const Point &point) { return point.GetX() == 37; }),
        point_vector.end());
    ```

    !!! note "std::remove_if"
        [🔗cppreference: std::remove,std::remove_if](https://en.cppreference.com/cpp/algorithm/remove)

        ```cpp 
        #include <algorithm>

        template <class ForwardIt, class UnaryPredicate>
        ForwardIt remove_if(ForwardIt first, ForwardIt last, UnaryPredicate p);
        ```

        - `first` `last` 要处理的前向迭代器区间 `[first, last)`
        - `p` 一元谓词,接受一个元素,返回`bool`,若返回`true`表示要移除.
        - 只持有迭代器,**无法改变容器大小** (故要配合`erase()`使用)
            - 顺序遍历 [first, last)
            - 把不满足谓词条件（即 `p(elem) == false`）的元素，依次 `移动赋值` 到区间的前部
            - 返回一个迭代器,指向新的逻辑结尾
            - `[first, new_end)` 是保留下来的元素；`[new_end, last)` 处于**有效但未指定**的状态（通常就是被移动走的元素留下的空壳），所以标准做法是紧接着 `erase(new_end, last)` 把它们真正删掉。

        [cppreference lambda expression](https://en.cppreference.com/cpp/language/lambda)

        ```cpp 
        // lambda表达式/匿名函数
        [](const Point& point) { return point.GetX() == 37; }
        [捕获列表](参数列表) mutable(可选) 异常说明(可选) -> 返回类型(可选) { 函数体 }
        ```

        - 函数体默认看不到外部局部变量，必须通过**捕获列表**显式捕获

        ```cpp 
        int x = 10;
        auto f = [x]() { return x + 1; };   // 拷贝 x 的当前值
        auto f_r = [&x]() { return x + 1; };
        x = 100;
        // 按值捕获实在lambda创建的时候完成拷贝
        std::cout << f();   // 11，不是 101
        std::cout << f_r(); // 101 
        // ⚠️ 按引用捕获具有悬空风险.
        int a = 1, b = 2;
        auto f1 = [=]() { return a + b; };   // a、b 都按值
        auto f2 = [&]() { return a + b; };   // a、b 都按引用
        // 可以将对象移入lambda
        std::string s = "hello";
        auto f = [s = std::move(s)]() { return s; };
        ```
    
    <div class="admonition note">
    <p class="admonition-title">先看动画，再回去读上面的语义</p>
    <p>下面用<strong>显式双指针循环</strong>复现 <code>std::remove_if</code> 的内部动作：<code>read</code> 扫描全部元素，<code>write</code> 指向“下一个要保留的位置”。这正好解释了为什么 <code>remove_if</code> 不需要改变容器大小，却能把保留的元素挤到前面。</p>

    ```algo-player
    title: remove_if + erase · 双指针压缩
    meta: C++ · vector<int> · O(n)
    lang: cpp
    array: [3, 37, 1, 37, 5, 2]
    code: |
      int write = 0;
      for (int read = 0; read < (int)v.size(); ++read) {
          if (v[read] != 37) {
              v[write++] = v[read];
          }
      }
      v.erase(v.begin() + write, v.end());
    frames:
      - line: 1
        duration: 2000
        caption: write = 0，指向“下一个要保留的位置”；它之前的位置都已经是最终结果。
        pointers: {write: 0}
      - line: 2
        caption: read = 0，从数组开头扫描。
        pointers: {write: 0, read: 0}
      - line: 3
        caption: v[0] = 3，不是要删除的 37，保留。
        pointers: {write: 0, read: 0}
        tone: ok
      - line: 4
        caption: 把 3 写到 v[write]；write 前进到 1。此时 v[0] 仍是 3，看不出变化。
        pointers: {write: 1, read: 0}
        visited: [0]
      - line: 2
        caption: read = 1，遇到第一个 37。
        pointers: {write: 1, read: 1}
        visited: [0]
      - line: 3
        caption: 37 == 37，谓词为真，直接跳过；write 不动，这就是“删除”。
        pointers: {write: 1, read: 1}
        tone: warn
        visited: [0]
      - line: 2
        caption: read = 2，v[2] = 1，保留。
        pointers: {write: 1, read: 2}
        visited: [0]
      - line: 4
        caption: v[1] = 1，把 1 挤到前面；write = 2。数组变成 [3, 1, 1, 37, 5, 2]。
        pointers: {write: 2, read: 2}
        array: [3, 1, 1, 37, 5, 2]
        visited: [0, 2]
      - line: 2
        caption: read = 3，又一个 37，跳过。
        pointers: {write: 2, read: 3}
        visited: [0, 2]
      - line: 2
        caption: read = 4，v[4] = 5，保留。
        pointers: {write: 2, read: 4}
        visited: [0, 2]
      - line: 4
        caption: v[2] = 5，write = 3；数组变成 [3, 1, 5, 37, 5, 2]。
        pointers: {write: 3, read: 4}
        array: [3, 1, 5, 37, 5, 2]
        visited: [0, 2, 4]
      - line: 2
        caption: read = 5，v[5] = 2，保留。
        pointers: {write: 3, read: 5}
        visited: [0, 2, 4]
      - line: 4
        caption: v[3] = 2，write = 4；数组变成 [3, 1, 5, 2, 5, 2]。
        pointers: {write: 4, read: 5}
        array: [3, 1, 5, 2, 5, 2]
        visited: [0, 2, 4, 5]
      - line: 7
        duration: 2600
        caption: write = 4 就是新的逻辑结尾；erase 掉 [4, 6)，得到 [3, 1, 5, 2]。remove_if 本身只搬移，erase 才真正改大小。
        tone: ok
        pointers: {write: 4}
        result: [3, 1, 5, 2]
        visited: [0, 2, 4, 5]
    ```
    </div>

    !!! tip "和 `std::remove_if` 对上"
        - 动画里的 `read` 就是 `remove_if` 的迭代器 `first` 一路走到 `last`；
        - `write` 就是它内部“下一个写回位置”，返回值就是 `v.begin() + write`；
        - `[write, end)` 里的元素处于**有效但未指定**状态，所以必须再 `erase`，不能只调用 `remove_if` 就以为删掉了

=== "set"
    !!! note "std::set"
        `std::set` 是 C++ 标准库 `<set>` 中的**有序、唯一**关联容器(associative containers)。
        它通常基于**红黑树**实现（标准未强制要求具体平衡树），元素自动按 `Compare`（默认 `std::less<T>`）升序排列，插入、删除、查找均为 `O(log n)`。它不提供下标访问，元素**不可直接修改**，需要修改时先 `erase` 再 `insert`。

    ```cpp 
    #include <set>

    std::set<int> int_set; // 声明一个 int 集合

    // 可以使用 insert() 或者 emplace() 来插入集合
    for (int i = 1; i <= 5; ++i) {
        int_set.insert(i);
    }

    for (int i = 6; i <= 10; ++i) {
        int_set.emplace(i);
    }

    // 可以使用 find() 函数来查找某一元素,其返回一个迭代器,指向对应元素.如果指向末尾则表明该set不含所需要的元素
    auto search = int_set.find(2); // auto推导为std::set<int>::iterator
    if (search != int_set.end()) {
        std::cout << "Element 2 is in int_set.\n";
    }

    // 使用 count() 计数,统计 set 中具有指定键的元素数量
    if (int_set.count(11) == 0) {
        std::cout << "Element 11 is not in the set.\n";
    }
    if (int_set.count(3) == 1) {
        std::cout << "Element 3 is in the set.\n";
    }

    // 可以使用erase()删除元素
    // 使用迭代器遍历 set
    std::cout << "Printing the elements of the iterator:\n";
    for (std::set<int>::iterator it = int_set.begin(); it != int_set.end();
        ++it) {
        // 我们可以通过解引用迭代器来访问元素本身。
        std::cout << *it << " ";
    }
    ```
=== "unordered_map"
    !!! note "std::unordered_map"
        `std::unordered_map` 是 C++ 标准库 `<unordered_map>` 中的**无序、键唯一**关联容器。
        它基于**哈希表**实现，元素按哈希值分桶存储，不保证遍历顺序。
        平均情况下插入、删除、查找均为 `O(1)`，最坏 `O(n)`。键不可直接修改，需要修改时先 `erase` 再 `insert`。

    ```cpp 
    #include <unordered_map>
    #include <utility> // 引入std::make_pair
    std::unordered_map<std::string, int> map; // 声明一个 string -> int 映射

    // 使用 insert() 插入
    map.insert({"foo", 2});
    // insert()也接受 std::pair作为参数
    map.insert(std::make_pair("jignesh", 445));

    // insert()一次可以插入多个元素
    map.insert({{"spam", 1}, {"eggs", 2}, {"garlic rice", 3}});

    // 可以类似于数组的方式插入/更新键值对
    map["bacon"] = 5;

    // find 函数用于在 unordered map 中查找元素
    auto result = map.find("jignesh"); // 迭代器类型
    if (result != map.end()) {
        // 这是从迭代器访问键/值对的一种方式。
        std::cout << "Found key " << result->first << " with value "
                << result->second << std::endl;

        // 解引用迭代器是从迭代器访问键/值对的另一种方法。
        std::pair<std::string, int> pair = *result;
        std::cout << "DEREF: Found key " << pair.first << " with value "
                << pair.second << std::endl;
    }

    // count 函数返回 unordered map 中具有指定键的元素数量
    size_t count = map.count("spam");
    if (count == 1) {
        std::cout
            << "A key-value pair with key spam exists in the unordered map.\n";
    }
    // 使用erase()来删除键值对
    map.erase(map.find("garlic rice"));
    // 使用迭代器遍历 unordered_map
    std::cout << "Printing the elements of the iterator:\n";
    for (std::unordered_map<std::string, int>::iterator it = map.begin();
        it != map.end(); ++it) {
        // 我们可以通过解引用迭代器来访问元素本身。
        std::cout << "(" << it->first << ", " << it->second << "), ";
    }
    ```
=== "auto关键字" 
    !!! note "auto"
        `auto` 是 C++11 引入的**类型推导占位符**，让编译器从初始化表达式推导变量类型。
        它不改变类型系统，只是减少冗余书写。
        
        核心规则：**`auto` 的推导规则与模板参数推导一致**（按值推导会丢弃引用和顶层 `const`）。需要保留引用/`const` 时显式写 `auto&`、`const auto&`；需要精确类型用 `decltype(auto)`

        ```cpp 
        // 1) auto默认会复制对象
        std::vector<int> int_values = {1, 2, 3, 4};
        auto copy_int_values = int_values; // 拷贝
        auto& ref_int_values = int_values; // 引用

        // 2) auto最常用于 range-for
        std::vector<int> vec = {1, 2, 3, 4};
        std::cout << "Printing elements in vector with auto...\n";
        for (const auto& elem : vec) {
            std::cout << elem << " ";
        }
        std::cout << std::endl;
        ```

### C++标准库(STL)内存
智能指针是一种用于内存管理的数据结构，C++ 标准库中常用的有 `unique_ptr` 和 `shared_ptr`，都能自动处理内存分配与释放,并在**底层包含原始指针**,换句话说,他们都是原始指针的**包装类**.
=== "unique_ptr"
    !!! note "智能指针-unique_ptr"
        `std::unique_ptr<T>` 是 C++11 引入的**独占所有权智能指针**：同一时刻只有一个 unique_ptr 拥有对象，
        离开作用域自动 delete；不能拷贝，只能移动。
        默认删除器下大小通常与裸指针相同，是典型的“**零开销抽象**”（zero-overhead abstraction）

    ```cpp
    #include <memory> // 包含std::unique_ptr

    // 只观察/修改 Point，不参与所有权：传 Point&（或 Point*）即可
    void SetXTo445(Point &p) { p.SetX(445); }

    // 初始化一个空的 std::unique_ptr 
    std::unique_ptr<Point> u1;
    // 使用默认构造函数初始化唯一指针
    std::unique_ptr<Point> u2 = std::make_unique<Point>();
    // 使用自定义构造函数初始化唯一指针
    std::unique_ptr<Point> u3 = std::make_unique<Point>(2, 3);

    // unique_ptr 类有一个bool类型的转换函数,用来判断指针U是否包含管理的数据
    if (u1) {
        // 这一行并不会打印
        std::cout << "u1's value of x is " << u1->GetX() << std::endl; 
    }
    if (u2) {
        // 这会打印，因为 u2 不为空，并且包含一个管理的 Point 实例。
        std::cout << "u2's value of x is " << u2->GetX() << std::endl;
    }

    // 由于 unique_ptr 是独占所有权，所以不存在拷贝构造函数
    // std::unique_ptr<Point> u4 = u3;   // 错误：unique_ptr 不可拷贝
    // 但是可以通过 std::move 移交所有权
    std::unique_ptr<Point> u4 = std::move(u3);
    std::cout << "Pointer u3 is " << (u3 ? "not empty" : "empty") << std::endl; // empty
    std::cout << "Pointer u4 is " << (u4 ? "not empty" : "empty") << std::endl; // not empty
    // 只修改对象：传 Point&，所有权完全不受影响
    SetXTo445(*u4);
    std::cout << "Pointer u4's x value is " << u4->GetX() << std::endl; // 值会发生改变但所有权仍在u4
    ```
    ![](../images/P0_unique_ptr_ownership.svg)

    🌟🌟{++始终使用 std::make_unique() 创建 unique_ptr ++}
=== "shared_ptr"
    !!! note "std::shared_ptr"
        `std::shared_ptr` 是 C++11 引入的**共享所有权智能指针**，定义于 `<memory>`.
        多个 `shared_ptr` 可以指向同一个对象，内部通过**引用计数**追踪拥有者数量；
        当最后一个 `shared_ptr` 被销毁或重置时，对象自动 `delete`.
        它解决了 `unique_ptr` 不能共享的问题，但带来额外开销（控制块、原子计数）和**循环引用**风险.

    ```cpp 
    #include<memory> // 包含 std::shared_ptr 功能
    #include<utility> // 包含 utility 头文件以使用 std::move

    // 通过共享指针参数作为引用传递,修改共享指针内部 Point 对象的函数
    void modify_ptr_via_ref(std::shared_ptr<Point> &point) { point->SetX(15); }

    // 通过将共享指针参数作为右值引用传递，修改共享指针内部 Point 对象的函数
    void modify_ptr_via_rvalue_ref(std::shared_ptr<Point> &&point) { point->SetY(645);}

    // ⚠️ 按值传递共享指针
    void copy_shared_ptr_in_function(std::shared_ptr<Point> point) {
    std::cout << "Use count of shared pointer is " << point.use_count()
              << std::endl;
    }

    // 初始化共享指针
    std::shared_ptr<Point> s1; // 初始化空
    std::shared_ptr<Point> s2 = std::make_shared<Point>(); // 默认构造函数
    std::shared_ptr<Point> s3 = std::make_shared<Point>(2, 3); // 自定义构造函数

    // 与 unique_ptr一样,内置Bool函数
    std::cout << "Pointer s1 is " << (s1 ? "not empty" : "empty") << std::endl; // 空
    std::cout << "Pointer s2 is " << (s2 ? "not empty" : "empty") << std::endl; // 非空
    std::cout << "Pointer s3 is " << (s3 ? "not empty" : "empty") << std::endl; // 非空

    // use_count() 返回与当前 shared_ptr 共享同一控制块（同一对象）的 shared_ptr 数量
    std::cout
        << "Number of shared pointer object instances using the data in s3: "
        << s3.use_count() << std::endl; // 输出1
    // 共享指针可以使用拷贝赋值和拷贝构造函数
    std::shared_ptr<Point> s4 = s3;
    std::cout << "Number of shared pointer object instances using the data in s3 "
                "after one copy: "
                << s3.use_count() << std::endl; // 输出2 s3, s4
    std::shared_ptr<Point> s5(s4);
    std::cout << "Number of shared pointer object instances using the data in s3 "
                "after two copies: "
                << s3.use_count() << std::endl; // 输出3, s3, s4, s5
    s3->SetX(445);
    // 此时 s3, s4, s5指向同一对象,故而值均会改变
    // 可以使用 std::move 来移动 std::shared_ptr 的所有权
    std::shared_ptr<Point> s6 = std::move(s5); // ⚠️ 移动后 s5 为空
    // 此时s3, s4, s6指向同一个对象,而s5为空
    std::cout << "Pointer s5 is " << (s5 ? "not empty" : "empty") << std::endl;
    std::cout << "Number of shared pointer object instances using the data in s3 "
                "after two copies and a move: "
                << s3.use_count() << std::endl;
    // 使用引用与右值引用来传递 std::shared_ptr
    modify_ptr_via_ref(s2); // 传递引用
    // 注意：这里只是把 s2 绑定到 shared_ptr&& 参数上，并没有移动所有权；
    // 函数内部没有 std::move 走它，所以 s2 仍然有效。
    modify_ptr_via_rvalue_ref(std::move(s2));

    // 与 unique_ptr 不同，共享指针可以按值传递：函数拥有该 shared_ptr 的一份副本，函数结束时副本销毁、引用计数减一
    copy_shared_ptr_in_function(s2); // 调用这个函数之前之后 use_count均为1,但调用过程中为2
    ```
    ![](../images/P0_shared_ptr_control_block.svg)

### C++标准库(STL)同步原语

!!! abstract "四种原语，一张表"
    | 原语 | 解决的问题 | 关键点 | 标准 |
    | --- | --- | --- | --- |
    | `std::mutex` | 同一时刻只允许一个线程进入临界区 | `lock/unlock`，优先 RAII | C++11 |
    | `std::scoped_lock` | 一次锁住多个 mutex，避免加锁顺序死锁 | 构造锁全部，析构全解锁 | C++17 |
    | `std::condition_variable` | 条件不满足时睡眠，条件满足时被唤醒 | 必须配 `unique_lock` + 谓词 | C++11 |
    | `std::shared_mutex` + `shared_lock` / `unique_lock` | 多读者并发、写者独占 | 读锁共享，写锁独占 | C++17 |

=== "mutex"
    !!! note "mutex（互斥锁）"
        `mutex` 是“**mut**ual **ex**clusion”的缩写，即**互斥量**。
        
        它是一种同步原语：同一时刻只允许**一个线程**进入被保护的代码段（临界区），其他线程必须等待。
        
        它用来解决多线程**数据竞争**问题——当多个线程同时读写同一份数据时，保证访问是串行的。
        
        C++11 在 `<mutex>` 中提供 `std::mutex`，并配套 `std::lock_guard`、`std::unique_lock` 等 RAII 封装

    ```cpp 
    #include <iostream> // std::cout
    #include <mutex>    // std::mutex
    #include <thread>   // std::thread
    ```

    ```cpp
    int count = 0; // 定义一个全局计数变量
    std::mutex m; // 声明并默认初始化一个互斥锁

    void add_count() {
        m.lock(); // 在访问共享资源 count 之前获得锁 P
        count += 1;
        m.unlock(); // 在访问完共享资源 count 之后释放锁 V
    }

    int main() {
        std::thread t1(add_count); // 创建线程 t1，执行 add_count()
        std::thread t2(add_count); // 创建线程 t2，执行 add_count()
        t1.join(); // 等待t1结束
        t2.join(); // 等待t2结束

        std::cout << "Printing count: " << count << std::endl; // 打印 2；不加锁是数据竞争（未定义行为），可能输出 1、2 或其他值
        return 0;
    }
    ```
    !!! warning "手写 lock/unlock 的隐患"
        `m.lock()` 和 `m.unlock()` 之间如果抛异常，`unlock()` 不会执行，锁永远不释放；实际代码优先用 `std::lock_guard` / `std::scoped_lock` / `std::unique_lock`，让析构函数自动解锁。

    ![](../images/P0_mutex_timeline.svg)

=== "scoped_lock"
    !!! note "std::scoped_lock"
        `std::scoped_lock` 是 **C++17** 引入的 RAII 互斥锁封装，定义于 `<mutex>`。
        
        它构造时**同时锁住一个或多个 mutex**，析构时**自动全部解锁**。
        多锁时内部使用**死锁避免算法**（基于 `try_lock` 回退，等价于 `std::lock`；注意这不是“银行家算法”），无需关心加锁顺序。
        
        它是 `std::lock_guard` 的升级版：单锁时行为相同，多锁时直接替代 `std::lock` + `lock_guard(adopt_lock)` 的繁琐写法。

    ```cpp 
    #include <iostream> // std::cout
    #include <mutex>    // std::scoped_lock
    #include <thread>   // std::thread

    // 定义一个全局 count 变量和一个互斥锁，供两个线程使用
    int count = 0;
    std::mutex m;

    void add_count() {
        // std::scoped_lock 的构造函数允许线程获取互斥锁 m
        std::scoped_lock slk(m);
        count += 1;
    }

    int main() {
        std::thread t1(add_count);
        std::thread t2(add_count);
        t1.join();
        t2.join();

        std::cout << "Printing count: " << count << std::endl;
        return 0;
    } // 这个例子中scoped_lock与上一个例子结果一致.
    ```
    ![](../images/P0_scoped_lock_deadlock.svg)

=== "condition_variable"
    !!! note "std::condition_variable"
        `std::condition_variable` 是 C++11 引入的**条件变量**，定义于 `<condition_variable>`.
        
        它用于线程间**等待/通知**：一个线程在某个条件不满足时**阻塞等待**，另一个线程在条件满足时**通知**它醒来.
        
        它必须配合 `std::mutex` 和 `std::unique_lock<std::mutex>` 使用，不能单独工作.
        
        核心用途是解决“忙等待”问题——让线程睡眠而不是空转轮询.

    ```cpp 
    #include <condition_variable> // std::condition_variable
    #include <iostream>           // std::cout
    #include <mutex>              // std::mutex / std::unique_lock
    #include <thread>             // std::thread

    std::mutex m;              // 保护 count
    int count = 0;
    std::condition_variable cv; // 声明并默认初始化条件变量

    void add_count_and_notify() {
        std::scoped_lock slk(m);
        count +=1; // 线程计数变量加一
        if (count == 2) { 
            // 如果计数值为2, 它将会通知一个正在等待的线程
            cv.notify_one();
        }
    }

    void waiter_thread() {
        std::unique_lock<std::mutex> lk(m);
        cv.wait(lk, []{ return count == 2; });

        std::cout << "Printing count: " << count << std::endl;
    }
    int main() {
        std::thread t1(add_count_and_notify);
        std::thread t2(add_count_and_notify);
        std::thread t3(waiter_thread);
        t1.join();
        t2.join();
        t3.join();
        return 0;
    }
    ```
    !!! warning "两个经典错误"
        - **不带谓词**：`cv.wait(lk);` 醒来后不重新检查条件，遇到虚假唤醒会直接往下走。
        - **先 notify 后 wait**：通知不是“存款”，不会保存；等待线程会一直睡到下一次通知。谓词版 `wait` 能处理“通知已经发生”的情况，但仍要求共享状态可检查。

    ![](../images/P0_cv_wait_notify.svg)

=== "使用多个 C++ STL 同步原语库实现锁"
    !!! note "读写锁（Reader-Writer Lock）"
        读写锁解决的问题是：**多个读者可以同时读，但写者必须独占**.

        普通 `mutex` 只允许一个线程进入临界区，即使多个线程只是读取也会互相阻塞。
        读写锁区分两种加锁方式：**共享锁（读锁）**允许多个线程同时持有；**独占锁（写锁）**同一时刻只允许一个线程持有，且与任何读锁互斥.

    C++ 没有名为 `read_write_lock` 的单独类，但 C++17 的 `std::shared_mutex` 本身就是读写锁；配合 `std::shared_lock`（读锁）和 `std::unique_lock`（写锁）使用即可。

    - `shared_mutex` 允许共享的只读加锁也允许独占的只写加锁
    - `shared_lock` 可用作 RAII 风格的**读锁**
    - `unique_lock` 可用于 RAII 风格**写锁**

    ```cpp 
    #include <iostream>     // std::cout
    #include <shared_mutex> // std::shared_mutex / std::shared_lock
    #include <string>       // std::to_string
    #include <thread>       // std::thread

    int count = 0;
    std::shared_mutex m; // 是一种既允许共享加锁，也允许独占加锁的互斥锁
    // 这个函数使用 std::shared_lock（读锁等价物）来获得对 count 变量的只读共享访问，并读取 count 变量
    void read_value() {
        // 读者线程可以共享持有锁
        std::shared_lock<std::shared_mutex> lk(m);
        std::cout << "Reading value " + std::to_string(count) + "\n" << std::flush;
    }

    // 这个函数使用 std::unique_lock（写锁等价物）来获得对 count 变量的独占访问，并写入该值
    void write_value() {
        // 写者线程必须独占锁
        std::unique_lock<std::shared_mutex> lk(m);
        count += 3;
    }

    int main() {
        // 构造六个线程对象, 其中两个写四个读
        // 由于并行具体结构并不确定
        std::thread t1(read_value);
        std::thread t2(write_value);
        std::thread t3(read_value);
        std::thread t4(read_value);
        std::thread t5(write_value);
        std::thread t6(read_value);

        t1.join();
        t2.join();
        t3.join();
        t4.join();
        t5.join();
        t6.join();

        return 0;
    }
    ```
    !!! note "读写锁的边界"
        `shared_mutex` 只保证“读锁之间可并发、读写/写写互斥”，不保证写者优先；读者持续到来时写者可能饥饿。读锁下修改共享数据仍是数据竞争，编译器不会阻止。

    ![](../images/P0_rwlock.svg)

    
