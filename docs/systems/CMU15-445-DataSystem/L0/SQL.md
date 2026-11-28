# 极简 SQL 语法

```sql
-- 示例数据，假设已存在
-- users:  id, name, city, age
-- orders: id, user_id, amount, created_at
```
## 1. SELECT：要哪些列

### 语法

```sql
SELECT 列1, 列2
FROM 表名;
```

### 案例

```sql
SELECT name, city
FROM users;
```

`*` 表示全部列，但正式查询中建议写出具体列名：避免带回不需要的字段，也让结果更可预测。

```sql
-- 不推荐（练习时可以用）
SELECT * FROM users;

-- 推荐
SELECT id, name, city FROM users;
```

!!! tip "列别名"
    用 `AS` 给列起别名，结果更易读：
    ```sql
    SELECT name AS 姓名, city AS 城市
    FROM users;
    ```


## 2. WHERE：要哪些行

### 语法

```sql
SELECT 列
FROM 表名
WHERE 条件;
```

### 案例

```sql
SELECT name, age
FROM users
WHERE city = '杭州'
  AND age >= 18;
```

常用比较符：`=`、`!=`、`>`、`<`、`>=`、`<=`。组合条件用 `AND`（同时满足）、`OR`（满足其一），括号可以明确优先级。

**区间与模糊匹配：**

```sql
-- BETWEEN：闭区间
SELECT name, age
FROM users
WHERE age BETWEEN 18 AND 30;

-- LIKE：% 匹配任意多个字符，_ 匹配单个字符
SELECT name
FROM users
WHERE name LIKE '张%';

-- IN：在集合中
SELECT name, city
FROM users
WHERE city IN ('杭州', '上海');
```

!!! warning "空值判断不能用 ="
    `WHERE city = NULL` 永远不返回任何行。必须用 `IS NULL` 或 `IS NOT NULL`。
    ```sql
    -- 正确
    SELECT name FROM users WHERE city IS NULL;
    ```


## 3. ORDER BY 与 LIMIT：控制顺序与数量

### 语法

```sql
SELECT 列
FROM 表名
WHERE 条件
ORDER BY 列 [ASC|DESC]
LIMIT n [OFFSET m];
```

### 案例

```sql
SELECT name, age
FROM users
WHERE age >= 18
ORDER BY age DESC
LIMIT 10;
```

`ASC` 升序（默认），`DESC` 降序。可以按多列排序：先按 `city` 升序，同一城市内再按 `age` 降序。

```sql
SELECT name, city, age
FROM users
ORDER BY city ASC, age DESC;
```

`LIMIT n OFFSET m` 常用于分页：跳过前 `m` 条，再取 `n` 条。

!!! tip "不写 ORDER BY，顺序不保证"
    数据库返回行的顺序是**未定义**的。需要稳定顺序时，始终写上 `ORDER BY`。


## 4. 聚合与 GROUP BY：从明细到汇总

### 语法

```sql
SELECT 分组列, 聚合函数(列)
FROM 表名
WHERE 行筛选条件
GROUP BY 分组列
HAVING 组筛选条件;
```

聚合函数：`COUNT`、`SUM`、`AVG`、`MAX`、`MIN`。

### 案例：每个城市的用户数与平均年龄

```sql
SELECT city,
       COUNT(*)   AS user_count,
       AVG(age)   AS avg_age
FROM users
GROUP BY city;
```

### WHERE 与 HAVING 的分工

- `WHERE`：在**分组之前**筛选行。
- `HAVING`：在**分组之后**筛选组，可以跟聚合函数。

```sql
SELECT city, COUNT(*) AS cnt
FROM users
WHERE age >= 18           -- 先筛掉未成年用户
GROUP BY city
HAVING COUNT(*) > 100;    -- 再筛掉人数不足 100 的城市
```

!!! warning "WHERE 里不能直接使用聚合函数"
    下面的写法会报错：
    ```sql
    -- 错误
    SELECT city FROM users WHERE COUNT(*) > 10 GROUP BY city;
    ```
    聚合结果的筛选必须放在 `HAVING` 中。


## 5. JOIN：把多张表拼起来

数据往往拆在不同表中：用户在 `users`，订单在 `orders`，通过 `orders.user_id = users.id` 关联。

### INNER JOIN（可简写为 JOIN）

只保留**两边都能匹配**的行。

```sql
SELECT u.name, o.amount, o.created_at
FROM users u
JOIN orders o ON o.user_id = u.id
WHERE o.amount > 100;
```

### LEFT JOIN

以**左表为主**，左表的行全部保留；右表没有匹配时，右表列填 `NULL`。

```sql
-- 所有用户及其订单金额（没有订单的用户也会列出，amount 为 NULL）
SELECT u.name, o.amount
FROM users u
LEFT JOIN orders o ON o.user_id = u.id;
```

### 用 LEFT JOIN 找“没有下过单的用户”

```sql
SELECT u.name
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.id IS NULL;
```

!!! danger "JOIN 最常见的两个错误"
    1. **忘记写 ON 条件**：会产生笛卡尔积，行数暴涨，数据完全失真。
    2. **把右表的筛选写进 WHERE（LEFT JOIN 场景）**：会把本应保留的 `NULL` 行过滤掉，`LEFT JOIN` 悄悄退化为 `INNER JOIN`。
    
    规则：**连接关系写在 `ON`，对最终结果的筛选写在 `WHERE`。**


## 6. 子查询：把一条查询的结果当作另一条查询的输入

### 标量子查询（返回单个值）

```sql
-- 找出年龄等于最小年龄的用户
SELECT name, age
FROM users
WHERE age = (SELECT MIN(age) FROM users);
```

### IN 子查询（返回一列值）

```sql
-- 下过金额大于 500 的订单的用户
SELECT name
FROM users
WHERE id IN (
    SELECT user_id
    FROM orders
    WHERE amount > 500
);
```

!!! tip "子查询的适用场景"
    子查询适合“分两步想”的逻辑。但并不是所有子查询都需要：能用 `JOIN` 清晰表达的场景，`JOIN` 通常更好读，执行计划也可能更优。先写出正确的，再根据可读性调整。


## 7. 一条完整查询的“书写顺序”与“执行顺序”

### 书写顺序（你打字时的顺序）

```sql
SELECT ...
FROM ...
JOIN ... ON ...
WHERE ...
GROUP BY ...
HAVING ...
ORDER BY ...
LIMIT ...
```

### 逻辑执行顺序（数据库实际计算的顺序）

```
FROM / JOIN → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT
```

!!! info "为什么 WHERE 里不能用 SELECT 中定义的别名？"
    因为 `WHERE` 在 `SELECT` **之前**执行，此时别名还不存在。同理，`GROUP BY` 和 `HAVING` 通常也看不到 `SELECT` 中刚创建的别名（不同数据库有差异，但按标准逻辑顺序理解最安全）。

```sql
-- 错误：WHERE 中引用了 SELECT 的别名
SELECT amount * 2 AS double_amount
FROM orders
WHERE double_amount > 100;

-- 正确：在 WHERE 中使用原始表达式
SELECT amount * 2 AS double_amount
FROM orders
WHERE amount * 2 > 100;
```


## 8. 一页速查

| 需求 | 语法要点 |
|---|---|
| 选列 | `SELECT 列1, 列2` |
| 选行 | `WHERE 条件` |
| 空值 | `IS NULL` / `IS NOT NULL`，**不用** `= NULL` |
| 模糊 | `LIKE '张%'` |
| 集合 | `IN (...)` |
| 排序 | `ORDER BY 列 DESC` |
| 限制 | `LIMIT n OFFSET m` |
| 分组聚合 | `GROUP BY 列` + `COUNT/SUM/AVG/MAX/MIN` |
| 组后筛选 | `HAVING 聚合条件` |
| 内连接 | `JOIN ... ON ...` |
| 左连接 | `LEFT JOIN ... ON ...` |
| 反连接（找缺失） | `LEFT JOIN ... WHERE 右表主键 IS NULL` |


## 9. 动手练习

使用 `users` 和 `orders` 两张表完成：

1. 查询所有年龄在 18 到 30 岁之间、按年龄升序排列的用户。
2. 统计每个用户在 2026 年的订单总金额，只显示总金额超过 500 的用户。
3. 用 `LEFT JOIN` 找出从未下过单的用户。

??? success "参考答案"
    ```sql
    -- 练习 1
    SELECT name, age
    FROM users
    WHERE age BETWEEN 18 AND 30
    ORDER BY age ASC;

    -- 练习 2
    SELECT u.name, SUM(o.amount) AS total
    FROM users u
    JOIN orders o ON o.user_id = u.id
    WHERE o.created_at >= '2026-01-01'
      AND o.created_at <  '2027-01-01'
    GROUP BY u.id, u.name
    HAVING SUM(o.amount) > 500;

    -- 练习 3
    SELECT u.name
    FROM users u
    LEFT JOIN orders o ON o.user_id = u.id
    WHERE o.id IS NULL;
    ```
