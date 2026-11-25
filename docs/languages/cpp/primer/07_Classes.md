---
title: 第 7 章 · 类
---

!!! tip "第 7 章 · 类"
    **§7.1–§7.6 ｜ 计划 Day 18–21 ｜ 约 75 页**

    本章解决的问题：**（读完用一句话补上）**

!!! note "相关章节" 
    [Chapter 13 Copy Control: Learn how to control what happens when objects are copied, moved, assigned, or destroyed.](13_Copy_Control.md)

    [Chapter14 Operations_and_Conversions: Learn how to deﬁne our own operators.](14_Overloaded_Operations_and_Conversions.md)
## 本章地图

- [ ] 7.1 定义抽象数据类型
- [ ] 7.2 访问控制与封装
- [ ] 7.3 类的其他特性
- [ ] 7.4 类的作用域
- [ ] 7.5 构造函数再探
- [ ] 7.6 类的静态成员

## 7.1 定义抽象数据类型

`Designing the Sales_data Class`

### 成员函数(member functions) | 方法 
成员函数的定义([Defzine-6.1]()) 和声明([Declare-6.1.2]())与普通函数并无区别.

- 成员函数必须`声明`在类的内部,但可以`定义`在类的内部或者外部
- 在类内部定义的函数，隐式地是内联函数([inline]())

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
> 关于构造函数更多的内容见 
> 
> [Chapter 7.5 Constructors Revisited](07_Classes.md)
> 
> [Chapter 15.7 Constructors and Copy Control](15_Object_Oriented_Programming.md), 
> 
> [Chapter 18.1.3 Function try Blocks and Constructos]()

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

!!! warning "更近一步"
    [Chapter 13 Copy Control 理解拷贝 赋值与销毁,内存管理之类的东西]()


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

- **要点**：
- **示例**：
- **易错 / 疑问**：

## 7.5 构造函数再探

- **要点**：
- **示例**：
- **易错 / 疑问**：

## 7.6 类的静态成员

- **要点**：
- **示例**：
- **易错 / 疑问**：

## 本章作业

- [ ] 设计 `Date` 类：构造时校验日期、`const` 成员函数、`operator<<` 友元。
- [ ] 把 `Sales_data` 改成 `private` 成员 + `friend` 的 IO 运算符，重跑 Lab 1 的解析。
- [ ] 写一个带 `static` 计数的类，打印构造 / 拷贝 / 析构时的计数变化。

## 自测

- [ ] 合上书，能复述本章每个小节的核心结论
- [ ] 能不看书写出本章用到的关键代码
- [ ] 书上的练习全部做过，卡住的题号：
