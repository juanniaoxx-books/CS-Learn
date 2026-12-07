### 链表
!!! tip "链表(LinkList)"
    链表是一种通过“指针”将零散内存块串联起来的线性数据结构。它的核心优势在于任意位置插入/删除均为 O(1)，代价则是无法随机访问(访问第 k 个元素需要 O(k) 时间).

    在`STL`中提供两种 [[std::list|双向链表]] 和 [[std::forward_list|单向链表]] 

    在算法竞赛中通常不会使用指针实现,而是用数组去模拟链表([链式前向星](https://oi-wiki.org/graph/save/#%E9%93%BE%E5%BC%8F%E5%89%8D%E5%90%91%E6%98%9F:~:text=%E6%8E%92%E5%BA%8F%E7%9A%84%E5%9C%BA%E5%90%88%EF%BC%8E-,%E9%93%BE%E5%BC%8F%E5%89%8D%E5%90%91%E6%98%9F,-%E6%96%B9%E6%B3%95))

#### 单链表
```diagram-player
demo: linked-list-storage
```

=== "链表节点"
    :::columns
    ```cpp 
    // 使用指针实现
    struct Node{
        Node(int val, Node *n) 
            : value(val), next(n) 
        {}

        int value;
        Node *next;
    };
    ```
    |||
    ```cpp 
    // 使用数组模拟
    const int N = 1e5+10;
    // idx 当前可用的节点下标
    // e[N] 存储节点值
    // ne[N] 存储下一个节点的下标
    int idx, e[N], ne[N], head;
    void init() {
        head = -1, idx = 0;
    }
    ```
    :::

=== "链表插入(头插)"
    :::columns
    ```cpp 
    // 使用指针实现
    // 新建节点，next 指向原头节点，再让 head 指向新节点
    void add_to_head(int x) {
        head = new Node(x, head);
    }
    ```
    |||
    ```cpp 
    // 使用数组模拟
    void add_to_head(int x) {
        e[idx] = x, ne[idx] = head;
        head = idx++;
    }
    ```
    :::

=== "删除第 k个插入的数后面的一个数"
    :::columns
    ```cpp 
    // 使用指针实现
    void remove(Node *k) {
        if (k == head) {          // 删头节点
            head = head->next;
            delete k;
            return;
        }
        Node *p = head;
        while (p->next != k) p = p->next;  // 找前驱O(n)
        p->next = k->next;
        delete k;
    }
    ```
    |||
    ```cpp 
    // 使用数组模拟
    void remove_after(int k) {
        ne[k] = ne[ne[k]]; // O(1)
    }
    // 删除头节点：
    void remove_head() {
        head = ne[head];
    }
    ```
    :::

=== "在第k个数后面插入一个数"
    :::columns
    ```cpp 
    // 使用指针实现 O(n)
    void insert_after(Node *head, int x) {
        Node *p = head;
        for (int i = 0; i < k - 1; ++i) p = p->next;
        p->next = new Node(x, p->next);
    }
    ```
    |||
    ```cpp 
    // 使用数组模拟 O(1)
    void insert_after(int k, int x) {  // 这里的 k 是下标
        e[idx] = x;
        ne[idx] = ne[k];  // 新节点指向 k 的下一个
        ne[k] = idx++;    // k 指向新节点
    }
    ```
    :::


#### 双链表
```cpp 
// 使用数组模拟
cosnt int N = 1e5 + 10;
int e[N], l[N], r[N], idx; // 和单链表差不多
void init(){
    r[0] = 1, l[1] = 0;//0号元素的右指针指向一号元素，一号元素的左值针指向0号元素。
    idx = 2;//用掉了两个元素0，1
}
```
### 栈
!!! tip "栈(stack)"
    栈(Stack) 是一种只允许在一端（栈顶）进行插入和删除的线性数据结构，遵循“**后进先出**”原则。

    它的核心优势是：**栈顶**插入/删除均为 O(1)，实现简单、常数小。代价则是：只能访问栈顶元素，无法随机访问，访问中间元素需要先弹出上方元素。

    在 STL 中提供 [[std::stack|默认基于 std::deque 实现，也可以指定 vector 或 list 作为底层容器]]，它是一个容器适配器(adaptor)

    在算法竞赛中通常使用数组模拟. 而不直接使用[[std::stack]]

```diagram-player
demo: array-stack
```
#### 单调栈
!!! tip "单调栈"
    在入栈前，把破坏栈内单调性的元素弹出，使栈内元素始终保持单调递增或单调递减.

    核心优势: 每个元素最多入栈、出栈各一次，整体 O(n), 常用于求 “每个元素左边/右边第一个比它大/小的元素”

### 队列
!!! tip "队列(Queue)"
    队列是一种只允许在队尾插入、队头删除的线性数据结构，遵循“先进先出”原则

    核心优势：队头删除、队尾插入均为 O(1)，天然适合模拟“排队”“按顺序处理”的过程。代价：只能访问队头/队尾，无法随机访问中间元素

    STL 中提供 [[std::queue|默认基于 std::deque]]，同样是容器适配器.

    在算法竞赛中通常使用数组模拟. 而不直接使用[[std::queue]]
```diagram-player
demo: array-queue 
```
#### 单调队列
!!! tip "单调队列(Monotonic queue)"
    在入队前，从队尾弹出破坏单调性的元素，使队列内元素始终保持单调递增或单调递减；同时从队头弹出已经“过期”的元素（不在当前窗口内）

    核心优势：每个元素最多入队、出队各一次，整体 O(n)，常用来求滑动窗口最值, 只适合处理窗口最值、带单调性的 DP 优化等问题，不能替代一般队列.
### KMP
```diagram-player
demo: kmp
```
!!! tip "KMP"
    KMP 是一种字符串单模式匹配算法，用于在文本串 `s` 中查找模式串 `p` 的所有出现位置。核心是预处理模式串的 **next数组**,记录“失配时模式串应该跳到哪里”。

    核心优势：利用已匹配信息避免回溯文本串指针，匹配复杂度 O(n + m)。代价：需要额外 O(m) 空间存 next 数组，且 next 数组的理解和边界处理容易写错
### Trie(字典树)
```diagram-player
demo: trie
```
!!! tip "字典树(Trie/前缀树)"
    Trie（字典树/前缀树） 是一种用于高效存储和查询字符串集合的树形结构。每条边代表一个字符，从根到某节点的路径拼成一个前缀；节点上的标记表示该前缀是否是一个完整单词

    核心优势：插入和查询一个长度为 L 的字符串均为 O(L)，与集合大小无关，且天然支持前缀查询。代价：空间开销较大，需要为每个节点保存子节点指针/数组

    竞赛中通常用数组模拟（每个节点一个下标），子节点用二维数组或哈希表存
### 并查集
```diagram-player
demo: union-find
```
!!! tip "并查集(Disjoint Set Union)"
    并查集是一种用于维护若干个不相交集合的数据结构，支持两种核心操作：合并两个集合、查询某元素属于哪个集合。每个集合用一棵**树**表示，树根代表集合编号，节点存父指针。

    核心优势：配合**路径压缩 + 按秩合并**，单次操作均摊接近 O(α(n))（α 为反阿克曼函数，实际可视为常数）。代价：只能合并、不能分裂（不支持删除/拆分），且不维护集合内部顺序。
### 堆
!!! tip "堆(Heap)"
    堆是一种满足堆序性质的完全二叉树：**大根堆**中父节点 >= 子节点，**小根堆**中父节点 <= 子节点。它通常用数组存储，下标 `i` 的左右儿子为 `2i、2i+1` 

    核心优势：取最值 O(1)，插入和删除堆顶均为 O(log n)，建堆 O(n)。代价：只能快速访问最值，不能随机访问或有序遍历；查找任意元素 O(n).

    STL 中提供优先队列 [[std::priority_queue|默认大根堆]]
### 哈希表
!!! tip "哈希(Hash)"
    哈希是一种通过哈希函数把键映射到固定范围下标、从而实现近似 O(1) 插入/查询/删除的技术。核心问题是冲突处理，常用**拉链法**（每个桶挂链表）或**开放寻址法**（线性探测等）

    核心优势：平均 O(1) 的查找/插入/删除，适合去重、计数、映射。代价：最坏情况可能退化到 O(n)，需要处理冲突；哈希函数设计不当或数据被针对时可能被卡

    STL里面提供 [[std::unordered_map|存储键值对(key-value)]] , [[std::unordered_set|存储键(key)本身]] 底层均为 **哈希桶(Hash Table with Separate Chaining)**
