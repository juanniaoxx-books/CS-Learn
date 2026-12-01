!!! note "参考链接🔗"
    - [实验汉化文档](../Project/P0.md)
    - [实验原文文档](https://15445.courses.cs.cmu.edu/fall2025/project0/)
    - [Count-Min Sketch](https://en.wikipedia.org/wiki/Count%E2%80%93min_sketch)

## 阅读源码

=== "HashFunction(size_t seed)"
    首先来看函数签名

    ```cpp 
    inline auto HashFunction(size_t seed) -> std::function<size_t(const KeyType &)>
    ```

    - `inline` 由于是在函数定义在类内, 这个inline是冗余的[^1]
    - `auto xxx -> xxx` (C11)尾置返回类型,等价于

    ```cpp 
    // 返回一个 "可调用对象", 其接受参数类型为const KeyType &, 返回类型为 size_t
    inline std::function<size_t(const KeyType &)> HashFunction(size_t seed)
    ```

    ```cpp 
    return [seed, this](const KeyType &item) -> size_t {
        auto h1 = std::hash<KeyType>{}(item); // 对 key 本身做标准库哈希
        auto h2 = bustub::HashUtil::CombineHashes(seed, SEED_BASE); // 把行号混成一个常量
        return bustub::HashUtil::CombineHashes(h1, h2) % width_; // 把 key 的哈希和行的盐一起再哈希，取模
    };
    ```
    `HashFucntion`直接返回一个`lambda表达式`[^2]
    !!! tip "返回类型"
        为什么不直接返回`lambda`而是返回`std::function`呢?  查看这个函数的使用, 要把 `depth_` 个哈希函数存进同一个 `std::vector`，而每个 lambda 的类型都是独一无二的，必须**类型擦除**才能放进同一个容器
    ```txt 
    seed = 0 → h2₀ = hash({0, 15445})   ┐
    seed = 1 → h2₁ = hash({1, 15445})   ├─ 三行各有一个固定盐
    seed = 2 → h2₂ = hash({2, 15445})   ┘

    对于 key = "A"：h1 只有一个，但
    col₀ = hash({h1, h2₀}) % width
    col₁ = hash({h1, h2₁}) % width   ← 三个互不相关的列号
    col₂ = hash({h1, h2₂}) % width
    ```

=== "CMS_TEST"
    先看一下测试文档有哪些内容是需要测试
    ```txt
    26:TEST(CountMinSketchTest, BasicTest1) 
    72:TEST(CountMinSketchTest, BasicTest2) 
    126:TEST(CountMinSketchTest, EdgeTest1) 
    134:TEST(CountMinSketchTest, EdgeTest2) 
    180:TEST(CountMinSketchTest, MoveTest) 
    248:TEST(CountMinSketchTest, ClearTest) 
    275:TEST(CountMinSketchTest, MergeTest) 
    354:TEST(CountMinSketchTest, ParallelTest) 
    396:TEST(CountMinSketchTest, ComplexParallelTest) 
    482:TEST(CountMinSketchTest, TopKBasicTest) 
    508:TEST(CountMinSketchTest, TopKDynamicTest) 
    535:TEST(CountMinSketchTest, TopKComprehensiveTest) 
    712:TEST(CountMinSketchTest, ContentionRatioTest) 
    ```

## 完成代码

=== "CountMinSketch(width, depth)"
[^1]: [在类内部定义的函数，隐式地是内联函数(inline function) --- C++primer 5th 7.1:](../../../languages/cpp/primer/07_Classes.md)
[^2]: [lambda表达式 --- C++primer 5th 10.3.2](../../../languages/cpp/primer/Book_chinese/c10.md)