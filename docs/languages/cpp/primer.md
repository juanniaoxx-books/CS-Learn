---
title: C++ Primer 5th
---

:::intro
**教材**：*Stanley B. Lippman / Josée Lajoie / Barbara E. Moo · 5th Edition · 基于 C++11*
:::


:::weeks
### W1 Day 1–7 · 第 1–3 章起步：类型与 string/vector

| 日期 | 章节 | 学习内容 | 练习 · 产出 |
| --- | --- | --- | --- |
| 第1天 | <span class="schedule-chap">Ch.1</span> | §1.1 编写一个简单的程序；§1.2 初识输入输出；§1.3 注释 | 编译第一个 main，理解 cout / cin / endl |
| 第2天 | <span class="schedule-chap">Ch.1</span> | §1.4 控制流；§1.5 类简介；§1.6 书店程序 | 写 while / for 求和；跑通 Sales_item 示例 <span class="schedule-lab">✓</span> |
| 第3天 | <span class="schedule-chap">Ch.2</span> | §2.1 基本内置类型 | 列表初始化、sizeof、有无符号混用的坑 |
| 第4天 | <span class="schedule-chap">Ch.2</span> | §2.2 变量 | 默认初始化、声明与定义、extern |
| 第5天 | <span class="schedule-chap">Ch.2</span> | §2.3 复合类型 | 引用与指针；指针 + const 的四种组合 |
| 第6天 | <span class="schedule-chap">Ch.2</span> | §2.4 const；§2.5 处理类型；§2.6 自定义数据结构 | auto / decltype；写一个 Sales_data <span class="schedule-lab">✓</span> |
| 第7天 | <span class="schedule-chap">Ch.3</span> | §3.1 using 声明；§3.2 string | string 的构造与常用操作 |
|||
### W2 Day 8–14 · 第 3–5 章：数组、表达式、语句

| 日期 | 章节 | 学习内容 | 练习 · 产出 |
| --- | --- | --- | --- |
| 第8天 | <span class="schedule-chap">Ch.3</span> | §3.3 vector | push_back、范围 for、size_type |
| 第9天 | <span class="schedule-chap">Ch.3</span> | §3.4 迭代器 | begin / end、迭代器运算、失效场景 |
| 第10天 | <span class="schedule-chap">Ch.3</span> | §3.5 数组；§3.6 多维数组 | 数组与指针、C 风格字符串、范围 for 的坑 <span class="schedule-lab">✓</span> |
| 第11天 | <span class="schedule-chap">Ch.4</span> | §4.1–4.6 基础 / 算术 / 逻辑 / 赋值 / 递增 / 成员访问 | 求值顺序、短路求值、左值右值 |
| 第12天 | <span class="schedule-chap">Ch.4</span> | §4.7–4.12 条件 / 位 / sizeof / 逗号 / 类型转换 / 优先级 | 隐式转换规则、位运算、优先级表 <span class="schedule-lab">✓</span> |
| 第13天 | <span class="schedule-chap">Ch.5</span> | §5.1–5.4 简单语句 / 作用域 / 条件 / 迭代 | 悬垂 else、switch 的 case 标号与 break |
| 第14天 | <span class="schedule-chap">Ch.5</span> | §5.5 跳转语句；§5.6 try 语句块和异常处理 | break / continue / goto、try-catch <span class="schedule-lab">✓</span> |
|||
### W3 Day 15–21 · 第 6–7 章：函数与类

| 日期 | 章节 | 学习内容 | 练习 · 产出 |
| --- | --- | --- | --- |
| 第15天 | <span class="schedule-chap">Ch.6</span> | §6.1 函数基础；§6.2 参数传递 | 局部静态对象、引用传参、数组形参 |
| 第16天 | <span class="schedule-chap">Ch.6</span> | §6.3 返回类型和 return；§6.4 函数重载 | 返回引用、重载与 const 形参 |
| 第17天 | <span class="schedule-chap">Ch.6</span> | §6.5 特殊用途；§6.6 函数匹配；§6.7 函数指针 | 默认实参 / inline / constexpr；函数指针 <span class="schedule-lab">✓</span> |
| 第18天 | <span class="schedule-chap">Ch.7</span> | §7.1 定义抽象数据类型 | 成员函数、this、const 成员函数 |
| 第19天 | <span class="schedule-chap">Ch.7</span> | §7.2 访问控制与封装；§7.3 类的其他特性 | friend、类型成员、内联函数 |
| 第20天 | <span class="schedule-chap">Ch.7</span> | §7.4 类的作用域；§7.5 构造函数再探 | 名字查找、初始化列表、委托构造 |
| 第21天 | <span class="schedule-chap">Ch.7</span> | §7.6 类的静态成员 | static 成员的定义与使用 <span class="schedule-lab">✓</span> |
|||
### W4 Day 22–28 · 第 8–10 章：IO、容器、算法

| 日期 | 章节 | 学习内容 | 练习 · 产出 |
| --- | --- | --- | --- |
| 第22天 | <span class="schedule-chap">Ch.8</span> | §8.1 IO 类 | 流的状态、缓冲区、条件状态 |
| 第23天 | <span class="schedule-chap">Ch.8</span> | §8.2 文件输入输出；§8.3 string 流 | ifstream / ofstream / stringstream <span class="schedule-lab">✓</span> |
| 第24天 | <span class="schedule-chap">Ch.9</span> | §9.1 顺序容器概述；§9.2 容器库概览 | 容器选型、迭代器范围 |
| 第25天 | <span class="schedule-chap">Ch.9</span> | §9.3 顺序容器操作；§9.4 vector 增长 | insert / erase 的迭代器失效、capacity |
| 第26天 | <span class="schedule-chap">Ch.9</span> | §9.5 额外的 string 操作；§9.6 容器适配器 | 数值转换、stack / queue / priority_queue <span class="schedule-lab">✓</span> |
| 第27天 | <span class="schedule-chap">Ch.10</span> | §10.1 概述；§10.2 初识泛型算法 | find / count / accumulate / sort |
| 第28天 | <span class="schedule-chap">Ch.10</span> | §10.3 定制操作 | lambda、bind、可调用对象 |
|||
### W5 Day 29–35 · 第 10–12 章：算法收尾、关联容器、动态内存

| 日期 | 章节 | 学习内容 | 练习 · 产出 |
| --- | --- | --- | --- |
| 第29天 | <span class="schedule-chap">Ch.10</span> | §10.4–10.6 再探迭代器 / 算法结构 / 特定容器算法 | 插入迭代器、算法分类、list 的成员算法 <span class="schedule-lab">✓</span> |
| 第30天 | <span class="schedule-chap">Ch.11</span> | §11.1 使用关联容器；§11.2 关联容器概述 | map / set、pair、关键字类型的要求 |
| 第31天 | <span class="schedule-chap">Ch.11</span> | §11.3 关联容器操作 | 下标、insert、find、范围查询 |
| 第32天 | <span class="schedule-chap">Ch.11</span> | §11.4 无序容器 | 桶、哈希、自定义类型做关键字 <span class="schedule-lab">✓</span> |
| 第33天 | <span class="schedule-chap">Ch.12</span> | §12.1 智能指针 | shared_ptr / unique_ptr / weak_ptr |
| 第34天 | <span class="schedule-chap">Ch.12</span> | §12.1 动态内存与异常 | new / delete、RAII、引用计数 |
| 第35天 | <span class="schedule-chap">Ch.12</span> | §12.2 动态数组 | allocator、动态数组的坑 |
|||
### W6 Day 36–42 · 第 12–14 章：动态内存收尾、拷贝控制、重载

| 日期 | 章节 | 学习内容 | 练习 · 产出 |
| --- | --- | --- | --- |
| 第36天 | <span class="schedule-chap">Ch.12</span> | §12.3 文本查询程序 | 用智能指针重写 TextQuery <span class="schedule-lab">✓</span> |
| 第37天 | <span class="schedule-chap">Ch.13</span> | §13.1 拷贝、赋值与销毁 | 拷贝构造 / 拷贝赋值 / 析构 |
| 第38天 | <span class="schedule-chap">Ch.13</span> | §13.2 拷贝控制和资源管理 | 三法则 / 五法则、引用计数 |
| 第39天 | <span class="schedule-chap">Ch.13</span> | §13.3 交换；§13.4 拷贝控制示例；§13.5 动态内存管理类 | swap、StrVec 的移动与拷贝 |
| 第40天 | <span class="schedule-chap">Ch.13</span> | §13.6 对象移动 | 右值引用、移动构造 / 移动赋值、std::move <span class="schedule-lab">✓</span> |
| 第41天 | <span class="schedule-chap">Ch.14</span> | §14.1–14.4 基本概念 / IO 运算符 / 算术与关系 / 赋值 | 重载的原则、IO 运算符的写法 |
| 第42天 | <span class="schedule-chap">Ch.14</span> | §14.5–14.7 下标 / 递增递减 / 成员访问 | operator[]、operator++、operator-&gt; |
|||
### W7 Day 43–49 · 第 14–16 章：重载收尾、OOP、模板

| 日期 | 章节 | 学习内容 | 练习 · 产出 |
| --- | --- | --- | --- |
| 第43天 | <span class="schedule-chap">Ch.14</span> | §14.8 函数调用；§14.9 类型转换与运算符 | 函数对象、转换运算符 <span class="schedule-lab">✓</span> |
| 第44天 | <span class="schedule-chap">Ch.15</span> | §15.1 概述；§15.2 定义基类和派生类 | 虚函数、override、动态绑定 |
| 第45天 | <span class="schedule-chap">Ch.15</span> | §15.3 虚函数；§15.4 抽象基类 | 纯虚函数、抽象类、final |
| 第46天 | <span class="schedule-chap">Ch.15</span> | §15.5 访问控制；§15.6 作用域；§15.7 构造与拷贝控制 | protected、继承中的构造 / 析构顺序 |
| 第47天 | <span class="schedule-chap">Ch.15</span> | §15.8 容器与继承；§15.9 文本查询再探 | 用指针容器保存多态对象 <span class="schedule-lab">✓</span> |
| 第48天 | <span class="schedule-chap">Ch.16</span> | §16.1 定义模板（函数模板） | 模板参数、实例化、模板与 inline |
| 第49天 | <span class="schedule-chap">Ch.16</span> | §16.1 定义模板（类模板） | 类模板成员、模板友元、成员模板 |
|||
### W8 Day 50–56 · 第 16 章收尾 + 缓冲 + 总复习

| 日期 | 章节 | 学习内容 | 练习 · 产出 |
| --- | --- | --- | --- |
| 第50天 | <span class="schedule-chap">Ch.16</span> | §16.2 模板实参推断 | 推断规则、显式实参、引用折叠 |
| 第51天 | <span class="schedule-chap">Ch.16</span> | §16.3 重载与模板；§16.4 可变参数模板 | 重载决议、参数包展开 |
| 第52天 | <span class="schedule-chap">Ch.16</span> | §16.5 模板特例化 | 全特化 / 偏特化、特例化的匹配 <span class="schedule-lab">✓</span> |
| 第53天 | <span class="schedule-chap">缓冲</span> | 缓冲：补第 1–12 章练习 | 把错题 / 没跑通的示例补完 |
| 第54天 | <span class="schedule-chap">缓冲</span> | 缓冲：补第 13–16 章练习 | 移动语义、模板练习 |
| 第55天 | <span class="schedule-chap">缓冲</span> | 综合：复刻 TextQuery + StrVec | 脱离书本，从零写一遍 |
| 第56天 | <span class="schedule-chap">缓冲</span> | 总复习：过目录 + 自测 | 每个知识点能写出最小示例 <span class="schedule-lab">✓</span> |
:::

## 笔记打卡
```checklist
title: "第 I 部分 · 基础"
icon: "📚"
items:
  - text: "第 1 章 · 开始"
    icon: "📖"
    status: todo
  - text: "第 2 章 · 变量和基本类型"
    icon: "📖"
    status: todo
  - text: "第 3 章 · 字符串、向量和数组"
    icon: "📖"
    status: todo
```
```checklist
title: "第 II 部分 · C++ 基础"
icon: "📚"
items:
  - text: "第 4 章 · 表达式"
    icon: "📖"
    status: todo
  - text: "第 5 章 · 语句"
    icon: "📖"
    status: todo
  - text: "第 6 章 · 函数"
    icon: "📖"
    status: todo
  - text: "第 7 章 · 类"
    href: "07_Classes/"
    icon: "📖"
    status: todo
```
```checklist
title: "第 III 部分 · 类设计者的工具"
icon: "📚"
items:
  - text: "第 8 章 · IO 库"
    href: "08_IO_Library/"
    icon: "📖"
    status: todo
  - text: "第 9 章 · 顺序容器"
    icon: "📖"
    status: todo
  - text: "第 10 章 · 泛型算法"
    icon: "📖"
    status: todo
  - text: "第 11 章 · 关联容器"
    icon: "📖"
    status: todo
  - text: "第 12 章 · 动态内存"
    icon: "📖"
    status: todo
```
```checklist
title: "第 IV 部分 · 高级主题"
icon: "📚"
items:
  - text: "第 13 章 · 拷贝控制"
    icon: "📖"
    status: todo
  - text: "第 14 章 · 重载运算与类型转换"
    icon: "📖"
    status: todo
  - text: "第 15 章 · 面向对象程序设计"
    icon: "📖"
    status: todo
  - text: "第 16 章 · 模板与泛型编程"
    icon: "📖"
    status: todo
```