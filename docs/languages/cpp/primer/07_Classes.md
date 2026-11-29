!!! tip "类 Class"
    [中文翻译版本(AI)](./Book_chinese/c7.md)

## 7.1 定义抽象数据类型

### 成员函数(member functions) | 方法 
成员函数的定义和声明与普通函数并无区别.

- 成员函数必须`声明`在类的内部,但可以`定义`在类的内部或者外部
- 在类内部定义的函数，隐式地是内联函数(inline function)

```cpp
// struct可以认为是一个默认public的类
struct Sales_data {
    // 成员函数 member functions
    std::string isbn() const { return bookNo;} // return this->bookNo
    Sales_data& combine(const Sales_data&);
    double avg_price() const;

    // 数据成员 member date
    std::string bookNo;
    unsigned units_sold = 0;
    double revenue = 0.0;
};

// 非成员函数\普通函数
Sales_data add(const Sales_data&, const Sales_data&);
std::ostream &print(std::ostream&, const Sales_data&);
std::istream &read(std::istream&, Sales_data&);
```

- 成员函数内部直接写成员名（如 bookNo），编译器会自动理解为通过隐含的 this 指针访问当前对象的成员，等价于写 this->bookNo；this 不用手写，./-> 也不用写
- `isbn() const` 这个`const` 是修改隐式的 this 指针的类型
    - 默认情况下`this`是一个指向"类类型为非 const 版本”的 const 指针
    - 这个`const`承诺调用它不会改变调用它的那个 Sales_data 对象的数据成员；它只读不写

```cpp
// 假设可以定义this 那么下面的函数与上面的函数实际等价
std::string Sales_data::isbn(const Sales_data *const this) {return this->isbn; }
```
!!! tips 
    Objects that are const, and references or pointers to const objects, may call only const member functions. (const 对象，以及指向 const 对象的引用或指针，只能调用 const 成员函数)

### 构造函数(Constructors)
- 构造函数的作用: 指明类如何初始化(initialize)
- 在类中构造函数可以有复数个也可能不含(默认初始化(Default initialized <- default Constructo))
    - 如果存在类内初始值,则用它来初始化该成员(`units_sold, revenue`)
    - 否则，对该成员进行默认初始化(`bookNo`)
- 构造函数大体上与通常的成员函数一致，但不含返回类型且不可以用const修饰
    - 初始化/写入对象的成员——它必须修改对象

```cpp
// 构造函数
Sales_data() = default; // 希望编译器保留默认初始化的操作
Sales_data(const std::string &s) : bookNo(s) { } 
Sales_data(const std::string &s, unsigned n, double p) 
            : bookNo(s), units_sold(n), revenue(p * n) { }
Sales_data(std::istream &) { read(is, *this)};
```

!!! note "Best Practices"
    构造函数不应覆盖类内初始值，除非是为了使用一个不同的初始值。如果你无法使用类内初始值，那么每个构造函数都应该显式初始化每一个内置类型的成员(Constructors should not override in-class initializers except to use a different initial value. If you can’t use in-class initializers, each constructor should explicitly initialize every member of built-in type)

## 7.2 访问控制与封装
> `public` 以被程序的任何部分访问。public 成员定义了该类的接口。
>
> `private` 可以被该类的成员函数访问，
> 但不能被使用该类的代码访问。private 部分封装（即隐藏）了实现

```cpp
class Sales_data {
    public:
        Sales_data() = default;
        Sales_data(const std::string &s) : bookNo(s) { }
        Sales_data(const std::string &s, unsigned n, double p) 
                    : bookNo(s), units_sold(n), revenue(p * n) { }
        Sales_data(std::istream &);
        std::string isbn() const { return bookNo;} 
        Sales_data& combine(const Sales_data&);
    private:
        double avg_price() const {return units_sold ? revenue/units_sold : 0; }
        std::string bookNo;
        unsigned int units_sold = 0;
        double revenue = 0.0;
};
```

在cpp中`struct`和`class`关键字都可以用来定义`类`区别在于前者默认所有成员都是`public`而后者可以
手动选择哪些是`public`那些事`private`

### 友元(Friends)
> 一个类可以通过将另一个类或函数声明为友元，来允许那个类或函数访问它的"非公有成员"

```cpp
class Sales_data {
    // friend declarations for nonmember Sales_data operations added
    // friend declarations for nonmember Sales_data operations added
    friend Sales_data add(const Sales_data&, const Sales_data&);
    friend std::istream &read(std::istream&, Sales_data&);
    friend std::ostream &print(std::ostream&, const Sales_data&);
    public:
    /**********/
};

// 类外声明
Sales_data add(const Sales_data&, const Sales_data&);
std::istream &read(std::istream&, Sales_data&);
std::ostream &print(std::ostream&, const Sales_data&);
```

!!! warning "友元函数的声明"
    尽管大多数编译器并不强制执行"友元函数必须先在该类之外声明才能使用",但是为友元提供单独的声明
    仍是个好主意. 
    
    **不要依赖编译器的非标准放宽行为，显式提供普通声明以保证代码的可移植性和标准合规性**

`friend class(友元类)` 友元类让另一个类的所有成员函数获得对本类全部成员的访问权；
**友元关系不传递**、单向、由授予方自己控制

```cpp
class Screen {
    // Window_mgr 的成员可以访问 Screen 类的私有部分
    friend class Window_mgr;
    // . . . Screen 类的其余部分
};
class Window_mgr {
public:
    // 窗口中每个屏幕的位置 ID
    using ScreenIndex = std::vector<Screen>::size_type;
    // 将给定位置上的 Screen 重置为全空白
    void clear(ScreenIndex);
private:
    std::vector<Screen> screens{Screen(24, 80, ' ')};
};

void Window_mgr::clear(ScreenIndex i) {
    // s 是对我们想要清除的那个 Screen 的引用
    Screen &s = screens[i];
    // 将该 Screen 的内容重置为全空白
    s.contents = string(s.height * s.width, ' ');
}
```

也可以指明让哪一个类的哪一个成员函数成为友元
```cpp
class Screen{
    // Window_mar::clear must have been declared before class Screen
    friend void Window_mgr::clear(ScreenIndex);
}
```

使用这种方法要十分注意代码的顺序

1. 定义 Window_mgr 类，它在其中声明 clear，但**不能定义 clear**
2. 定义 Screen 类，其中包括针对 clear 的友元声明
3. 定义 clear，此时它已经可以引用 Screen 中的成员了


## 7.3 类的其他特性

```cpp
class Screen {
    public:
        typedef std::string::size_type pos; // using pos = std::string::size_type;
        Screen () = default;
        Screen(pos ht, pos wd, char c) 
            : height(ht), width(wd),contents(ht * wd, c) { }
        char get() const { return contents[cursor]; }
        inline char get(pos ht, pos wd) const;
        Screen &move(pos r, pos c);
    private:
        pos cursor = 0;
        pos height = 0, width = 0;
        std::string contents;
};

// 可以在定义中额外添加inline关键词
inline Screen &Screen::move(pos r, pos c) {
    pos row = r * width;
    cursor = row + c;
    return *this;
}

// 类内定义的函数默认就是inline
char Screen::get(pos r, pos c) const {
    pos row = r * width;
    return contents[row + c];
}
```

- 使用`typdef`为类型引入类作用域内的别名，使接口不暴露底层类型的具体实现，从而便于修改
- 与普通成员不同，定义类型的成员必须在使用之前出现
- 内联成员函数的定义要和类定义放在同一个头文件里，而不是放到单独的 .cpp 源文件中

### `mutable` 
> mutable 用于修饰类的非静态数据成员，作用是：允许在 const 成员函数中修改这个成员
>
> 实现"逻辑上不改变对象状态、但物理上需要更新"的成员

```cpp
class Query {
public:
    // const 成员函数，但可以修改 times_called
    std::string get() const {
        ++times_called;        // 合法：times_called 是 mutable
        return result;
    }
    int count() const { return times_called; }

private:
    std::string result;
    mutable int times_called = 0;   // 可变成员
};
```

## 7.4 类的作用域

**类是一个作用域** 

- 在类外定义的成员函数必须同时给出类名与函数名

```cpp
void Window_mgr::clear(ScreenIndex i)
{
    Screen &s = screens[i];
    s.contents = string(s.height * s.width, ' ');
    // .... 
    // 上述内容均可以使用 Window_mgr类的内容
}
```

形参`i`的类型为类`Window_mgr` 这里可以不用写成 `Window_mgr::ScreenIndex i`,但另一方面函数的返回值出现在函数名之前,所有必须指出其所属的类.

```cpp 
class Window_mgr {
public:
    // 往窗口中添加一个 Screen，并返回其下标
    ScreenIndex addScreen(const Screen&);
    // 其他成员同前
};

// 返回类型是在进入 Window_mgr 作用域之前看到的
Window_mgr::ScreenIndex
Window_mgr::addScreen(const Screen &s)
{
    screens.push_back(s);
    return screens.size() - 1;
}
```

类的成员函数的定义与普通函数的名字查找有些许不同, 成员函数的定义，是在编译器处理完类中的所有声明之后才被处理的, 所以可以现在 `public` 里面定义各种成员函数,而后在 `private`中声明的变量. 


!!! tip "还没理解"
    类成员声明中的名字查找 ?

## 7.5 构造函数再探 {#constructor}

**成员是被初始化还是被赋值** 大多数情况下,可以忽略二者的区别但在如下特殊情况下必须初始化而不能赋值.

```cpp 
class ConstRef {
    public:
        ConstRef(int i1);
    private:
        int i;
        const int ci;
        int &ri;
};
// const 成员和引用成员必须初始化
ConstRef::ConstRef(int i1) {
    i = i1; // ✅
    ci = i1; // error
    ri = i; // error
}
// ⚠️ 初始化 const 或引用数据成员的唯一机会，就在构造函数初始值里
ConstRef::ConstRef(int i1) : i(i1), ci(i1), ri(i) { }
```

除上面这种情况外,还有一种情况 **所属类没有默认构造函数的成员**

核心原因在于`C++成员的生命周期`

```txt
分配对象内存
    ↓
按声明顺序初始化成员 --> const和引用成员发生在初始化成员的阶段
    ↓
执行构造函数体 ---> 进入函数体内部后 const成员不能修改 引用成员不能重新绑定
```

- 🌟 构造函数的成员按它们在类定义中出现的顺序初始化,而不是按构造函数列表的顺序初始化. 

### 委托构造函数(C++11)

**委托构造函数(delegating constructor)** 使用本类的另一个构造函数来完成自己的某些/全部初始化工作.

```cpp 
class Sales_data {
public:
    // 非委托构造函数：用对应的实参初始化成员
    Sales_data(std::string s, unsigned cnt, double price):
            bookNo(s), units_sold(cnt), revenue(cnt*price) { }
    // 其余构造函数全部委托给另一个构造函数
    Sales_data(): Sales_data("", 0, 0) {}
    Sales_data(std::string s): Sales_data(s, 0,0) {}
    Sales_data(std::istream &is): Sales_data()
                                        { read(is, *this); }
    // 其他成员同前
};
```
可以嵌套委托, 比如说`Sales_data(std::istream &is)`将任务委托给默认构造函数`Sales_data()`,而默认构造函数又将任务委托给`Sales_data(std::string s, unsigned cnt, double price)` 从而完成类的初始化. 

⚠️ 委托构造的执行过程, 会先执行被委托的函数的全部内容,在执行本函数体的内容.

### 默认构造函数
对于没有默认构造函数的类类型的成员,必是注意如下的一种潜在的Bug 

```cpp 
class NoDefault {
public:
    // NoDefault() = default;  注释掉这行就不会有bug, 假设这个类的成员均可默认初始化
    NoDefault(const std::string&);
    // 后面还有其他成员，但没有别的构造函数
};

struct A {  // 默认情况下 my_mem 是 public 的，见 § 7.2
    NoDefault my_mem;
};

A a;        // 错误：无法为 A 合成构造函数, 因为类型NoDefault有一个NoDefault(const std::string&)构造函数,此时编译器不会自动生成一个默认构造函数, 故而a.my_mem成员将无法初始化, 如果my_mem是保留了默认初始化类就不会有问题

struct B {
    B() {}  // 错误：b_member 没有初始值
    NoDefault b_member;
};
```

### 转换构造函数 与 `explicit` 关键字

**转换构造函数** 具有单参数的构造函数, 允许一种 从形参类型到该类类型的 `隐式类型转换`
```cpp
class Slaes_data {
    public:
        Sales_data(string &s) : bookNo(s);
};

string null_book = "9-999-99999-9"; // const char[14] --> string
item.combine(null_book); // null_book 会调用Sales_data(string &s) 构造函数进而构造一个临时的 Sales_data对象
```

⚠️ 类型转换仅允许`一次` 

```cpp 
// 错误：需要两次用户定义的转换：
//       (1) 把 "9-999-99999-9" 转成 string
//       (2) 再把那个（临时）string 转成 Sales_data
item.combine("9-999-99999-9");

// 正确: 需要显示转换一次
item.combine(string("9-999-99999-9")); // const char[14] --> string(显式), string --> Sales_data (隐式)
item.combine(Sales_data("9-999-99999-9")); // const char[14] --> string(隐式), string --> Sales_data (显式)
```

有的时候我们并不想要发生上述的那种类型转换,就需要 `exlicit` 关键字来禁止它
```cpp 
class Sales_data {
public:
    Sales_data() = default;
    Sales_data(const std::string &s, unsigned n, double p):
               bookNo(s), units_sold(n), revenue(p*n) { }
    explicit Sales_data(const std::string &s): bookNo(s) { }
    explicit Sales_data(std::istream&);
};

string null_book = "9-999-99999-9"

item.combine(null_book);  // 错误：string 构造函数是 explicit 的
item.combine(cin);        // 错误：istream 构造函数是 explicit 的

// explicit 函数只能用于直接初始化
Sales_data item1(null_book);  // 正确：直接初始化
// 错误：explicit 构造函数不能用于拷贝形式的初始化
Sales_data item2 = null_book;
```

### 聚合类与字面值常量类

不太好总结,建议直接开原文: **聚合类** : [原文链接🔗](./Book_chinese/c7.md#聚合类) | **字面值常量类** : [原文链接](./Book_chinese/c7.md#字面值常量类)

## 7.6 类的静态成员
**静态成员** : 「属于类本身、而不属于该类类型的某个具体对象」

=== "声明静态成员"

    ```cpp 
    // 声明静态成员 使用关键字 static, 可以使 public 也可以是 private
    class Account {
    public:
        void calculate() { amount += amount * interestRate; }
        static double rate() { return interestRate; }
        static void rate(double);
    private:
        std::string owner;
        double amount;
        static double interestRate;
        static double initRate();
    };
    ```

=== "使用类的静态成员"

    ```cpp 
    double r;
    r = Account::rate(); // 使用 :: 访问静态成员
    // 可以使用类的对象引用或者指针来访问静态成员
    Account ac1;
    Account *ac2 = &ac1;
    r = ac1.rate();      // 通过 Account 对象或引用
    r = ac2->rate();     // 通过指向 Account 对象的指针

    // 在类的内部,成员函数可以直接使用静态成员
    class Account {
    public:
        void calculate() { amount += amount * interestRate; }
    private:
        static double interestRate;
        // 其余成员同前
    };
    ```
=== "定义静态成员函数"

    ```cpp 
    // 在类外定义静态成员函数
    void Account::rate(double newRate)
    {
        interestRate = newRate;
    }
    // 定义并初始化一个静态数据成员
    double Account::interestRate = initRate();
    ```
=== "静态数据成员的类内初始化"

    ```cpp 
    // const 整型的静态成员 "可以" 在类内初始化
    class A {
        static const int n = 10; // 合法（可选）
    };
    // 或
    class B {
        static const int n;      // 仅声明
    };
    const int B::n = 20;         // 类外定义并初始化

    // constexpr 字面值类型的静态成员 "必须" 在类内初始化
    class A {
        static constexpr int period = 30; // 必须初始化；不能只声明
    };
    ```

    `static constexpr `如果只把它当编译期常量用，编译器直接替换，不需要类外定义；如果把它绑定到引用、取地址等，使它必须作为真实对象存在, 此时必须在类外提供定义, 且定义处不应该重复初始化.

    ```cpp
    class Account {
    public:
        static constexpr int period = 30;
        double daily_tbl[period];   // 只把 period 当数组维度 此时不需要在类外定义
    };
    void f(const int& x);
    // constexpr int Account::period; 
    f(Account::period);   // 这里需要 Account::period 的真实存储 则必须加上类外定义
    ```
=== "为什么用静态成员"

    ```cpp 
    // 静态数据成员可以是 "不完全类型", 即静态数据成员的类型可以是类本身,而非静态类型成员只能是类类型的引用或者指针(完整类型)
    class Bar {
    public:
        // ……
    private:
        static Bar mem1; // 正确：静态成员可以是不完全类型
        Bar *mem2;       // 正确：指针成员可以是不完全类型
        Bar mem3;        // 错误：数据成员必须是完全类型
    };
    // 静态数据成员可以作为 "默认实参"
    class Screen {
    public:
        // bkground 指静态成员
        // 它在类定义的后面才声明
        Screen& clear(char = bkground);
    private:
        static const char bkground;
    };
    ```
- 类的静态成员存在于任何对象之外, 不绑定在任何对象上(⚠️ 没有 `this` 指针), 不能声明为 `const`
- 类的静态成员函数可以定义在类外, 此时不需要也不应该重复 `static` 关键字, 即 `static` 关键字只应该使用在类内部
- 一般情况下**不能在类内**初始化静态成员, 而应该在类外定义并初始化每一个静态成员, 且 **只能定义一次**
- 对于`static const` 定义的 **可以** 在内部初始化, 对于 `static constexpr` {++必须++} 在内部初始化
    - 特别的对于 `static constexpr` 定义的成员如果只把它当编译期常量用，编译器直接替换，不需要类外定义；如果把它绑定到引用、取地址等，使它必须作为真实对象存在, 此时必须在类外提供定义, 且定义处不应该重复初始化
- 静态数据成员可以是 "[不完全类型](./Book_chinese/c7.md#incomplete-type)", 可以作为默认实参.
## 本章作业

- [ ] 设计 `Date` 类：构造时校验日期、`const` 成员函数、`operator<<` 友元。
- [ ] 把 `Sales_data` 改成 `private` 成员 + `friend` 的 IO 运算符，重跑 Lab 1 的解析。
- [ ] 写一个带 `static` 计数的类，打印构造 / 拷贝 / 析构时的计数变化。


## 脚注



