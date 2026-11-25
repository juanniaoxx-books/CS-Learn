---
title: C++ Primer 5th
---

!!! tip "C++ Primer 5th"
    *Stanley B. Lippman / Josée Lajoie / Barbara E. Moo · 5th Edition · 基于 C++11*

    16 章 · 8 周（56 天）· 每天 1.5–2h：**读一节 → 写一个最小示例 → 做本节练习 → 填笔记**。
    导航页只放「计划 + 目录」；每章页是**空白模板**（本章地图 + 小节提示 + 自测），边读边填。
    教材：[C++.Primer.5th.Edition_2013.pdf](primer/C++.Primer.5th.Edition_2013.pdf)

<div class="schedule-wrapper">
<table class="schedule-table schedule-table--fluid">
  <thead>
    <tr><th>日期</th><th>章节</th><th>学习内容</th><th>练习 · 产出</th></tr>
  </thead>
  <tbody>
    <tr class="week-separator"><td colspan="4"><span>⚡ W1</span> Day 1–7 · 第 1–3 章起步：类型与 string/vector</td></tr>
    <tr><td>第1天</td><td><span class="schedule-chap">Ch.1</span></td><td>§1.1 编写一个简单的程序；§1.2 初识输入输出；§1.3 注释</td><td>编译第一个 main，理解 cout / cin / endl </td></tr>
    <tr><td>第2天</td><td><span class="schedule-chap">Ch.1</span></td><td>§1.4 控制流；§1.5 类简介；§1.6 书店程序</td><td>写 while / for 求和；跑通 Sales_item 示例 <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第3天</td><td><span class="schedule-chap">Ch.2</span></td><td>§2.1 基本内置类型</td><td>列表初始化、sizeof、有无符号混用的坑 </td></tr>
    <tr><td>第4天</td><td><span class="schedule-chap">Ch.2</span></td><td>§2.2 变量</td><td>默认初始化、声明与定义、extern </td></tr>
    <tr><td>第5天</td><td><span class="schedule-chap">Ch.2</span></td><td>§2.3 复合类型</td><td>引用与指针；指针 + const 的四种组合 </td></tr>
    <tr><td>第6天</td><td><span class="schedule-chap">Ch.2</span></td><td>§2.4 const；§2.5 处理类型；§2.6 自定义数据结构</td><td>auto / decltype；写一个 Sales_data <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第7天</td><td><span class="schedule-chap">Ch.3</span></td><td>§3.1 using 声明；§3.2 string</td><td>string 的构造与常用操作 </td></tr>
    <tr class="week-separator"><td colspan="4"><span>⚡ W2</span> Day 8–14 · 第 3–5 章：数组、表达式、语句</td></tr>
    <tr><td>第8天</td><td><span class="schedule-chap">Ch.3</span></td><td>§3.3 vector</td><td>push_back、范围 for、size_type </td></tr>
    <tr><td>第9天</td><td><span class="schedule-chap">Ch.3</span></td><td>§3.4 迭代器</td><td>begin / end、迭代器运算、失效场景 </td></tr>
    <tr><td>第10天</td><td><span class="schedule-chap">Ch.3</span></td><td>§3.5 数组；§3.6 多维数组</td><td>数组与指针、C 风格字符串、范围 for 的坑 <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第11天</td><td><span class="schedule-chap">Ch.4</span></td><td>§4.1–4.6 基础 / 算术 / 逻辑 / 赋值 / 递增 / 成员访问</td><td>求值顺序、短路求值、左值右值 </td></tr>
    <tr><td>第12天</td><td><span class="schedule-chap">Ch.4</span></td><td>§4.7–4.12 条件 / 位 / sizeof / 逗号 / 类型转换 / 优先级</td><td>隐式转换规则、位运算、优先级表 <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第13天</td><td><span class="schedule-chap">Ch.5</span></td><td>§5.1–5.4 简单语句 / 作用域 / 条件 / 迭代</td><td>悬垂 else、switch 的 case 标号与 break </td></tr>
    <tr><td>第14天</td><td><span class="schedule-chap">Ch.5</span></td><td>§5.5 跳转语句；§5.6 try 语句块和异常处理</td><td>break / continue / goto、try-catch <span class="schedule-lab">✓</span></td></tr>
    <tr class="week-separator"><td colspan="4"><span>⚡ W3</span> Day 15–21 · 第 6–7 章：函数与类</td></tr>
    <tr><td>第15天</td><td><span class="schedule-chap">Ch.6</span></td><td>§6.1 函数基础；§6.2 参数传递</td><td>局部静态对象、引用传参、数组形参 </td></tr>
    <tr><td>第16天</td><td><span class="schedule-chap">Ch.6</span></td><td>§6.3 返回类型和 return；§6.4 函数重载</td><td>返回引用、重载与 const 形参 </td></tr>
    <tr><td>第17天</td><td><span class="schedule-chap">Ch.6</span></td><td>§6.5 特殊用途；§6.6 函数匹配；§6.7 函数指针</td><td>默认实参 / inline / constexpr；函数指针 <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第18天</td><td><span class="schedule-chap">Ch.7</span></td><td>§7.1 定义抽象数据类型</td><td>成员函数、this、const 成员函数 </td></tr>
    <tr><td>第19天</td><td><span class="schedule-chap">Ch.7</span></td><td>§7.2 访问控制与封装；§7.3 类的其他特性</td><td>friend、类型成员、内联函数 </td></tr>
    <tr><td>第20天</td><td><span class="schedule-chap">Ch.7</span></td><td>§7.4 类的作用域；§7.5 构造函数再探</td><td>名字查找、初始化列表、委托构造 </td></tr>
    <tr><td>第21天</td><td><span class="schedule-chap">Ch.7</span></td><td>§7.6 类的静态成员</td><td>static 成员的定义与使用 <span class="schedule-lab">✓</span></td></tr>
    <tr class="week-separator"><td colspan="4"><span>⚡ W4</span> Day 22–28 · 第 8–10 章：IO、容器、算法</td></tr>
    <tr><td>第22天</td><td><span class="schedule-chap">Ch.8</span></td><td>§8.1 IO 类</td><td>流的状态、缓冲区、条件状态 </td></tr>
    <tr><td>第23天</td><td><span class="schedule-chap">Ch.8</span></td><td>§8.2 文件输入输出；§8.3 string 流</td><td>ifstream / ofstream / stringstream <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第24天</td><td><span class="schedule-chap">Ch.9</span></td><td>§9.1 顺序容器概述；§9.2 容器库概览</td><td>容器选型、迭代器范围 </td></tr>
    <tr><td>第25天</td><td><span class="schedule-chap">Ch.9</span></td><td>§9.3 顺序容器操作；§9.4 vector 增长</td><td>insert / erase 的迭代器失效、capacity </td></tr>
    <tr><td>第26天</td><td><span class="schedule-chap">Ch.9</span></td><td>§9.5 额外的 string 操作；§9.6 容器适配器</td><td>数值转换、stack / queue / priority_queue <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第27天</td><td><span class="schedule-chap">Ch.10</span></td><td>§10.1 概述；§10.2 初识泛型算法</td><td>find / count / accumulate / sort </td></tr>
    <tr><td>第28天</td><td><span class="schedule-chap">Ch.10</span></td><td>§10.3 定制操作</td><td>lambda、bind、可调用对象 </td></tr>
    <tr class="week-separator"><td colspan="4"><span>⚡ W5</span> Day 29–35 · 第 10–12 章：算法收尾、关联容器、动态内存</td></tr>
    <tr><td>第29天</td><td><span class="schedule-chap">Ch.10</span></td><td>§10.4–10.6 再探迭代器 / 算法结构 / 特定容器算法</td><td>插入迭代器、算法分类、list 的成员算法 <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第30天</td><td><span class="schedule-chap">Ch.11</span></td><td>§11.1 使用关联容器；§11.2 关联容器概述</td><td>map / set、pair、关键字类型的要求 </td></tr>
    <tr><td>第31天</td><td><span class="schedule-chap">Ch.11</span></td><td>§11.3 关联容器操作</td><td>下标、insert、find、范围查询 </td></tr>
    <tr><td>第32天</td><td><span class="schedule-chap">Ch.11</span></td><td>§11.4 无序容器</td><td>桶、哈希、自定义类型做关键字 <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第33天</td><td><span class="schedule-chap">Ch.12</span></td><td>§12.1 智能指针</td><td>shared_ptr / unique_ptr / weak_ptr </td></tr>
    <tr><td>第34天</td><td><span class="schedule-chap">Ch.12</span></td><td>§12.1 动态内存与异常</td><td>new / delete、RAII、引用计数 </td></tr>
    <tr><td>第35天</td><td><span class="schedule-chap">Ch.12</span></td><td>§12.2 动态数组</td><td>allocator、动态数组的坑 </td></tr>
    <tr class="week-separator"><td colspan="4"><span>⚡ W6</span> Day 36–42 · 第 12–14 章：动态内存收尾、拷贝控制、重载</td></tr>
    <tr><td>第36天</td><td><span class="schedule-chap">Ch.12</span></td><td>§12.3 文本查询程序</td><td>用智能指针重写 TextQuery <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第37天</td><td><span class="schedule-chap">Ch.13</span></td><td>§13.1 拷贝、赋值与销毁</td><td>拷贝构造 / 拷贝赋值 / 析构 </td></tr>
    <tr><td>第38天</td><td><span class="schedule-chap">Ch.13</span></td><td>§13.2 拷贝控制和资源管理</td><td>三法则 / 五法则、引用计数 </td></tr>
    <tr><td>第39天</td><td><span class="schedule-chap">Ch.13</span></td><td>§13.3 交换；§13.4 拷贝控制示例；§13.5 动态内存管理类</td><td>swap、StrVec 的移动与拷贝 </td></tr>
    <tr><td>第40天</td><td><span class="schedule-chap">Ch.13</span></td><td>§13.6 对象移动</td><td>右值引用、移动构造 / 移动赋值、std::move <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第41天</td><td><span class="schedule-chap">Ch.14</span></td><td>§14.1–14.4 基本概念 / IO 运算符 / 算术与关系 / 赋值</td><td>重载的原则、IO 运算符的写法 </td></tr>
    <tr><td>第42天</td><td><span class="schedule-chap">Ch.14</span></td><td>§14.5–14.7 下标 / 递增递减 / 成员访问</td><td>operator[]、operator++、operator-&gt; </td></tr>
    <tr class="week-separator"><td colspan="4"><span>⚡ W7</span> Day 43–49 · 第 14–16 章：重载收尾、OOP、模板</td></tr>
    <tr><td>第43天</td><td><span class="schedule-chap">Ch.14</span></td><td>§14.8 函数调用；§14.9 类型转换与运算符</td><td>函数对象、转换运算符 <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第44天</td><td><span class="schedule-chap">Ch.15</span></td><td>§15.1 概述；§15.2 定义基类和派生类</td><td>虚函数、override、动态绑定 </td></tr>
    <tr><td>第45天</td><td><span class="schedule-chap">Ch.15</span></td><td>§15.3 虚函数；§15.4 抽象基类</td><td>纯虚函数、抽象类、final </td></tr>
    <tr><td>第46天</td><td><span class="schedule-chap">Ch.15</span></td><td>§15.5 访问控制；§15.6 作用域；§15.7 构造与拷贝控制</td><td>protected、继承中的构造 / 析构顺序 </td></tr>
    <tr><td>第47天</td><td><span class="schedule-chap">Ch.15</span></td><td>§15.8 容器与继承；§15.9 文本查询再探</td><td>用指针容器保存多态对象 <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第48天</td><td><span class="schedule-chap">Ch.16</span></td><td>§16.1 定义模板（函数模板）</td><td>模板参数、实例化、模板与 inline </td></tr>
    <tr><td>第49天</td><td><span class="schedule-chap">Ch.16</span></td><td>§16.1 定义模板（类模板）</td><td>类模板成员、模板友元、成员模板 </td></tr>
    <tr class="week-separator"><td colspan="4"><span>⚡ W8</span> Day 50–56 · 第 16 章收尾 + 缓冲 + 总复习</td></tr>
    <tr><td>第50天</td><td><span class="schedule-chap">Ch.16</span></td><td>§16.2 模板实参推断</td><td>推断规则、显式实参、引用折叠 </td></tr>
    <tr><td>第51天</td><td><span class="schedule-chap">Ch.16</span></td><td>§16.3 重载与模板；§16.4 可变参数模板</td><td>重载决议、参数包展开 </td></tr>
    <tr><td>第52天</td><td><span class="schedule-chap">Ch.16</span></td><td>§16.5 模板特例化</td><td>全特化 / 偏特化、特例化的匹配 <span class="schedule-lab">✓</span></td></tr>
    <tr><td>第53天</td><td><span class="schedule-chap">缓冲</span></td><td>缓冲：补第 1–12 章练习</td><td>把错题 / 没跑通的示例补完 </td></tr>
    <tr><td>第54天</td><td><span class="schedule-chap">缓冲</span></td><td>缓冲：补第 13–16 章练习</td><td>移动语义、模板练习 </td></tr>
    <tr><td>第55天</td><td><span class="schedule-chap">缓冲</span></td><td>综合：复刻 TextQuery + StrVec</td><td>脱离书本，从零写一遍 </td></tr>
    <tr><td>第56天</td><td><span class="schedule-chap">缓冲</span></td><td>总复习：过目录 + 自测</td><td>每个知识点能写出最小示例 <span class="schedule-lab">✓</span></td></tr>
  </tbody>
</table>
</div>

!!! note "怎么用这份模板"
    - **本章地图**：每读完一节勾掉一行；勾选状态存在浏览器本地，刷新不丢。
    - **小节提示**：每节就三行——`要点` 用自己的话写 3–5 条，`示例` 贴最小可编译代码，`易错 / 疑问` 记卡住的地方。
    - **本章作业**：每章 3 道小题，做完勾掉；做不动就回到对应小节，别抄答案。
    - **自测**：章末三条是过关标准；答不上来就回读对应小节。
    - **项目与实验**：7 个 Lab 按章节覆盖，对应章学完后做（Lab 0 先做，配好环境与测试流水线）。
    - 目录里每章右侧的 ❌ 也可以直接点，标记「这一章学完了」。

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 I 部分 · 基础<span class="collapsible-count">(3)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <p style="margin:.4rem .7rem .2rem;font-size:.72rem;color:var(--text-3);">语言的地基：类型、变量、复合类型、string/vector/数组</p>
        <a href="01_Getting_Started/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 1 章 · 开始</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="02_Variables_and_Basic_Types/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 2 章 · 变量和基本类型</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="03_Strings_Vectors_and_Arrays/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 3 章 · 字符串、向量和数组</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 II 部分 · C++ 基础<span class="collapsible-count">(4)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <p style="margin:.4rem .7rem .2rem;font-size:.72rem;color:var(--text-3);">表达式 / 语句 / 函数 / 类，写「像样代码」的必需品</p>
        <a href="04_Expressions/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 4 章 · 表达式</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="05_Statements/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 5 章 · 语句</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="06_Functions/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 6 章 · 函数</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="07_Classes/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 7 章 · 类</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 III 部分 · 类设计者的工具<span class="collapsible-count">(5)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <p style="margin:.4rem .7rem .2rem;font-size:.72rem;color:var(--text-3);">IO、容器、泛型算法、关联容器、动态内存</p>
        <a href="08_The_IO_Library/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 8 章 · IO 库</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="09_Sequential_Containers/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 9 章 · 顺序容器</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="10_Generic_Algorithms/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 10 章 · 泛型算法</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="11_Associative_Containers/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 11 章 · 关联容器</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="12_Dynamic_Memory/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 12 章 · 动态内存</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">📚</span>第 IV 部分 · 高级主题<span class="collapsible-count">(4)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <p style="margin:.4rem .7rem .2rem;font-size:.72rem;color:var(--text-3);">拷贝控制与移动、运算符重载、OOP、模板</p>
        <a href="13_Copy_Control/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 13 章 · 拷贝控制</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="14_Overloaded_Operations_and_Conversions/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 14 章 · 重载运算与类型转换</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="15_Object_Oriented_Programming/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 15 章 · 面向对象程序设计</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="16_Templates_and_Generic_Programming/" class="collapsible-item">
            <span><span class="item-icon">📖</span>第 16 章 · 模板与泛型编程</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>

<div class="collapsible">
    <div class="collapsible-header">
        <strong><span class="collapsible-icon">🧪</span>项目与实验（按章做）<span class="collapsible-count">(7)</span></strong>
        <span class="collapsible-toggle"><span>收起</span><span class="toggle-icon">▼</span></span>
    </div>
    <div class="collapsible-content">
        <a href="Lab/0_Setup_and_Testing/" class="collapsible-item">
            <span><span class="item-icon">🧪</span>Lab 0 · 环境与测试（先做）</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="Lab/1_Bookstore_CLI/" class="collapsible-item">
            <span><span class="item-icon">🧪</span>Lab 1 · 书店账单 CLI（§1–2、7、9–10、14）</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="Lab/2_TextQuery/" class="collapsible-item">
            <span><span class="item-icon">🧪</span>Lab 2 · TextQuery 文本查询器（§8–12）</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="Lab/3_StrVec/" class="collapsible-item">
            <span><span class="item-icon">🧪</span>Lab 3 · StrVec 手写动态数组（§12–13）</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="Lab/4_SmartPointers/" class="collapsible-item">
            <span><span class="item-icon">🧪</span>Lab 4 · 迷你智能指针（§12–13）</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="Lab/5_Expression_Interpreter/" class="collapsible-item">
            <span><span class="item-icon">🧪</span>Lab 5 · 表达式解释器（§9–10、15）</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
        <a href="Lab/6_MiniVector/" class="collapsible-item">
            <span><span class="item-icon">🧪</span>Lab 6 · 泛型 MiniVector + 算法（§9–10、16）</span>
            <span class="item-badge item-badge-incomplete">❌</span>
        </a>
    </div>
</div>
