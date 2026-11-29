!!! tip "IO库"
    [中文翻译版本(AI)](./Book_chinese/c8.md)

## 8.1 IO类

=== "基本性质"
    IO对象(`istream,ostream`这些流类)不可拷贝,不可赋值，也不可以移动, 而文件流与string不可拷贝,不可赋值,但支持移动.

    ```cpp 
    ofstream out1, out2;
    out1 = out2;              //  错误：不能对流对象赋值
    ofstream print(ofstream); //  错误：不能初始化 ofstream 参数
    out2 = print(out2);       //  错误：不能拷贝流对象
    ```

    **以流为形参或返回值的函数必须使用引用**

    ```cpp 
    void print(std::ostream os) {   // ❌ 按值传参：试图拷贝 ostream
        os << "hello";
    }

    void print(std::ostream &os) {   // ✅ 引用，不拷贝
        os << "hello";
    }
    ```
=== "条件状态"

    ```cpp 
    int ival;
    cin >> ival; // 如果我们输入非int类型的内容,这个流就会出错
    ```
    流是非常**脆弱**的，一旦出错, 此后对该流的所有IO操作均会失败, 故而我们在对流进行操作的时候务必确定其处于无错的状态, 才能从它读,向它写. 

    ```cpp 
    while (cin >> word)
        // 流正常才会执行后续代码
    ```

    [关于IO流的具体状态内容见原文](./Book_chinese/c8.md#探查流的状态)

=== "管理输出缓冲区"
    每个**输出流**都管理一个缓冲区(buffer), 用来保存程序读写的数据.

    ```cpp
    os << "please enter a value: ";
    ```
    如果仅有上面一行代码,则该文本可能立刻打出来,也可能只是被暂存在缓冲区后稍后再打印.

    ```cpp 
    cout << "hi!" << endl;  //  写出 hi 和一个换行，然后刷新缓冲区
    cout << "hi!" << flush; //  写出 hi，然后刷新缓冲区；不添加数据
    cout << "hi!" << ends;  //  写出 hi 和一个空字符，然后刷新缓冲区
    cout << unitbuf;         //  之后的所有写操作都会立即刷新
    //  任何输出都立即刷新，不使用缓冲
    cout << nounitbuf;       //  恢复为正常的缓冲方式
    ```


    - 缓冲区被刷新的情况
        - 程序正常结束(作为`main`函数返回的一部分)
            - ⚠️ 如果程序非正常结束, 并不会刷新缓冲区
        - 缓冲区可能被写满
        - 使用 `endl` 之类的操作符, 显示刷新缓冲区
            - `flush` 刷新并不添加其他字符
            - `ends` 刷新并在末尾添加一个空字符
        - 使用 `unitbuf` 操作符设置模式为 每次输出操作之后均清空缓冲区
        - 一个流被绑定到另一个流上面, 且那个流被读取或者写入的时候, 这个流就会被刷新
            - `cin`和`cerr`都被绑定在`cout`上

## 8.2 文件输入输出
`fstream`头文件定义了三个支持文件 IO 的类型：`ifstream` 从给定文件读取，`ofstream` 向给定文件写入，`fstream` 读写给定文件, 并且由于是从 `iostream` 继承而来, 所以可以使用所有 `iostream` 类的行为, 除此之外还有独属于`fstream`中定义的的操作. 具体操作见 [表8.3 fstream特有的操作](Book_chinese/c8.md#fstream-特有的操作)

<!--- TODO --->
=== "使用文件流对象"


<!--- TODO --->
=== "文件模式(file mode)" 


## 8.3 string流

<!--- TODO --->