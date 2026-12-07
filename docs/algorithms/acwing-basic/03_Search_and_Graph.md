![alt text](images/Tree_and_Graph.png)
### 树与图的存储
**树是一种特殊的图, 与图的存储方法相似(树是无环连通图)**, 常见的存储方法有 [[邻接表, 邻接矩阵]]

![alt text](images/邻接表与邻接矩阵.png)
=== "邻接表"

    ```cpp 
    // 无向图可以认为是存两条边的有向图 a->b, b->a, 所以下面仅考虑有向图
    // 使用数组模拟链表
    int h[N], e[N], ne[N], idx;

    // 添加一条边 a -> b
    void add(int a, int b) { 
        e[idx] = b, ne[idx] = h[a], h[a] = idx++;
    }

    // 初始化
    idx = 0;
    memset(h, -1, sizeof h);
    ```

=== "邻接矩阵"

    ```cpp 
    g[a][b]; // 存储边 a->b 
    ```
### 深度优先搜索 DFS
!!! warning "BFS与DFS"
    虽然BFS和DFS有模板代码, 但二者的难度都在于将问题抽象出来并且合理处理边界条件. 所以得具体问题具体分析!
```cpp 
int dfs(int u)
{
    st[u] = true; // st[u] 表示点u已经被遍历过

    for (int i = h[u]; i != -1; i = ne[i])
    {
        int j = e[i];
        if (!st[j]) dfs(j);
    }
}
```
=== "全排列"
    [Acwing 842.排列数字](https://www.acwing.com/problem/content/844/) 
    
    类似的 [LC46. 全排列 ✅](https://leetcode.cn/problems/permutations/) | [LC47. 全排列II](https://leetcode.cn/problems/permutations-ii/) | [LC48. 全排列III(Plus)](https://leetcode.cn/problems/permutations-iii/) | [LC49. 全排列IV(Plus)](https://leetcode.cn/problems/permutations-iv/)


    ```diagram-player
    demo: permutation-dfs
    ```

    ```cpp 
    void dfs(int u) {
        if (u == n) {
            for(int i = 0; i < n; ++i) cout << path[i] <<' ';
            puts("");
            return ;
        }
        
        for (int i = 1; i <= n; ++i) {
            if(!st[i]) {
                path[u] = i;
                st[i] = true;
                dfs(u + 1);
                st[i] = false;
                path[u] = 0;
            }
        }
        
    }
    ```
=== "N-皇后问题"
    [Acwing. 843 n-皇后问题](https://www.acwing.com/problem/content/845/)

    类似于: [LC 51. N皇后](https://leetcode.cn/problems/n-queens/description/) | [LC 52. N皇后II](https://leetcode.cn/problems/n-queens-ii/)

    ```diagram-player
    demo: n-queens
    ```

    ```cpp 
    void dfs(int x, int y, int s) {
        if (s > n) return ;
        if (y == n) y = 0, ++x;

        if (x == n) {
            if (s == n) {
                for (int i = 0; i < n; ++i) puts(g[i]);
                puts("");
            }
            return;
        }

        g[x][y] = '.';
        dfs(x, y + 1, s);

        if (!rows[x] && !cols[y] && !dg[x + y] && !udg[x - y + n]) {
            rows[x] = cols[y] = dg[x + y] = udg[x - y + n] = true;
            g[x][y] = 'Q';
            dfs(x, y + 1, s + 1);
            g[x][y] = '.';
            rows[x] = cols[y] = dg[x + y] = udg[x - y + n] = false;
        }
    }
    ```

=== "树的重心"
    [Acwing 846. 树的重心](https://www.acwing.com/problem/content/848/)

    [树的重心的具体介绍/性质](https://oi-wiki.org/graph/tree-centroid/)

    ```diagram-player
    demo: tree-centroid
    ```

    ```cpp
    // 使用dfs计算子树大小
    int dfs(int u) {
        st[u] = true;

        int size = 0;
        int sum = 0;

        for (int i = h[u]; i != -1; i = ne[i]) {
            int j = e[i];
            if (st[j]) continue;

            int s = dfs(j);
            size = max(size, s);
            sum += s;
        }

        size = max(size, n - sum - 1);
        ans = min(ans, size);

        return sum + 1;
    }
    ```



### 宽度优先搜索 BFS
```cpp 
queue<int> q;
st[1] = true; // 表示1号点已经被遍历过
q.push(1);

while (q.size())
{
    int t = q.front();
    q.pop();

    for (int i = h[t]; i != -1; i = ne[i])
    {
        int j = e[i];
        if (!st[j])
        {
            st[j] = true; // 表示点j已经被遍历过
            q.push(j);
        }
    }
}
```

=== "图中点的层次"
    [Acwing 847. 图中点的层次](https://www.acwing.com/problem/content/849/)

    ```diagram-player
    demo: graph-bfs-levels
    ```

    ```cpp 
    // bfs在不含权重/权重相同的图中可以寻找单源最短路
    int bfs() {
        memset(d, -1, sizeof d);
        int hh = 0, tt = -1;
        d[1] = 0;
        q[++tt] = 1;
        
        while(hh <= tt) {
            int t = q[hh++];

            for(int i = h[t]; i != -1; i = ne[i]) {
                int j = e[i];
                if (d[j] == -1) d[j] = d[t] + 1, q[++tt] = j;
            }
        }

        return d[n];
    }
    ```

### 拓扑排序
```diagram-player
demo: topsort-kahn
```

```cpp 
bool topsort()
{
    int hh = 0, tt = -1;

    // d[i] 存储点i的入度
    for (int i = 1; i <= n; i ++ )
        if (!d[i])
            q[ ++ tt] = i;

    while (hh <= tt)
    {
        int t = q[hh ++ ];

        for (int i = h[t]; i != -1; i = ne[i])
        {
            int j = e[i];
            if (-- d[j] == 0)
                q[ ++ tt] = j;
        }
    }

    // 如果所有点都入队了，说明存在拓扑序列；否则不存在拓扑序列。
    return tt == n - 1;
}
```

### 最短路问题

#### Dijkstra

#### bellman-ford 

#### spfa

#### floyd

### 最小生成树(MST)

#### Prim 

#### Kruskal

### 染色法判断二分图

### 匈牙利算法