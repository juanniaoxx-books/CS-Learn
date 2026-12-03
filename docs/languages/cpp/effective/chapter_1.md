:::intro
**时间**：⌛️ 2026.12.2 ~ 2026.12.3 [AI翻译版本 第一章 让自己习惯C++](https://juanniaoxx.github.io/Effective-morden-C-Chinese-Version/chapters/ec-ch01/)
:::


=== "条款 1　视 C++ 为一个语言联邦"
    `Item 1` 视 C++ 为一个语言联邦, 即将 C++ 拆分为 四个子集来学习已经应用, 分别是 `C`, `面向对象oop`, `模板` 与 `STL`. 

=== "条款 2　尽量以 const、enum、inline 替换 #define"

    ```cpp 
    // 在c语言中通常使用 宏来定义常数
    #define ASPECT_RATIO 1.653;
    // 而在Cpp中建议使用 const 来替换宏
    const double AspectRatio = 1.653;
    ```

    如果仅考虑最终的结果,二者在汇编层面应该都会被优化为一个`立即数`, 那么为什么要区分这二者呢？ 主要在于宏定义是被预处理器处理, 等编译器开始编译的时候是看不到变量 `ASPECT_RATIO` 只能看到数字 `1.653` 从而不会将其加入符号表, 如果在其他地方使用了这个值且出错了, 报错信息很可能只有1.653这个数字而没有其他信息. 但是`const`的折叠是编译器**有条件的优化**

    ```cpp
    // enum hack 
    class GamePlayer {
        private:
            enum { NumTurns = 5 }; // “enum hack”——让 NumTurns 成为 5 的符号名
            int scores[NumTurns]; // 没问题
        ...
    };
    // 不过在现代C++中一般也不会这么写了
    clss GamePlayer{
        private:
            static constexpr int NumTurns = 5; // C++11起, ⚠️C++17 默认inline 连外部定义也可以省去
            int scores[NumTurns];
    }

    // C++11/14 中，若其地址需要被获得, 则需要外部定义
    constexpr int GamePlayer::NumTurns;
    ```

    **使用inlie来取代宏定义的函数**

    ```cpp 
    // 在c中很常见的宏定义的函数
    #define CALL_WITH_MAX(a, b) f((a) > (b) ? (a) : (b))
    // 在现代c++中建议使用inline获得宏的全部效率和普通函数的全部可预期行为与类型安全
    template<typename T> 
    inline void callWithMax(const T& a, const T& b) 
    { 
        f(a > b ? a : b); 
    } // 当然对应比大小这种操作应该使用std::max/std::min 
    ```

=== "条款3 尽可能使用 const"


=== "条款4 确定对象被使用前已先被初始化"

    *不同翻译单元中定义的非局部静态对象的初始化相对次序是没有定义的* 使用局部静态对象代替非局部静态对象.


