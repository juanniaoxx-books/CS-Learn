---
title: Lab 2 · TextQuery 文本查询器
---

!!! tip "Lab 2 · TextQuery 文本查询器"
    **覆盖 §8、§9–§12 ｜ 建议 8–10h ｜ 难度 ★★★**

    给一个文本文件，输入单词就返回出现的行号与整行内容。练「共享数据 + 智能指针 + 容器 + 迭代器」的组合，也是 §12.3 的完整复刻。

## 目标

- 用 `shared_ptr` 共享「行数据」，查询结果不拷贝整本书
- 把「解析 → 建索引 → 查询 → 展示」拆成类与函数
- 输出顺序、空结果、重复行这些边界都能讲清

## 需求（必做）

1. 用法：`./lab2 <text.txt>`，进入循环：读一个词，输出 `word occurs N times` 与出现行（行号 + 该行内容，按行号升序）。
2. 分词规则：单词只由字母和数字组成，其余字符都作分隔；**区分大小写**；行号从 1 开始。
3. 查询不存在的词：输出 `word not found`，不退出。
4. EOF 或输入 `q` 退出，退出码 0。
5. 打不开文件：`stderr` 报错，退出码 2。
6. 行数据只存一份：`TextQuery` 与所有 `QueryResult` 共享同一份行向量（用 `shared_ptr` 做到，而不是拷贝 `vector<string>`）。

## 进阶（选做，任选 1–2 个）

- **上下文**：结果里多打印匹配行的前后各一行（带行号）。
- **词频 Top-K**：`freq N` 命令，输出出现次数最多的 N 个词（次数相同按字典序）。
- **布尔查询**：支持 `word1 & word2`、`word1 | word2`、`~word1` 与括号（对应 §15.9 的再探；先做单层 `&` 即可）。
- 把 `QueryResult` 做成可迭代对象：`for (const auto &line : qr)` 直接遍历结果。

## 接口建议

```cpp
class QueryResult;

class TextQuery {
public:
    explicit TextQuery(std::ifstream &in);
    QueryResult query(const std::string &word) const;

private:
    std::shared_ptr<std::vector<std::string>> file_;
    std::map<std::string, std::shared_ptr<std::set<line_no>>> wm_;
};

class QueryResult {
    friend std::ostream &print(std::ostream &, const QueryResult &);

public:
    using line_no = std::vector<std::string>::size_type;
    QueryResult(std::string word,
                std::shared_ptr<std::set<line_no>> lines,
                std::shared_ptr<std::vector<std::string>> file);

    std::set<line_no>::const_iterator begin() const;
    std::set<line_no>::const_iterator end() const;

private:
    std::string sought_;
    std::shared_ptr<std::set<line_no>> lines_;
    std::shared_ptr<std::vector<std::string>> file_;
};
```

## 验收用例

| 场景 | 期望 |
|---|---|
| 单词出现 3 次（其中 2 次同一行） | `occurs 3 times`，行号去重后 2 行 |
| 不存在的词 | `word not found` |
| 空行、纯标点行 | 不产生单词，不崩溃 |
| 大小写不同的同一词 | 视为两个不同的词 |
| 文件结尾无换行 | 最后一行仍被收入 |
| 连续查询 5 个词 | 索引只构建一次（可打印 build 次数验证） |

## 验收清单

- [ ] `-Wall -Wextra -Werror` 零警告，ASan/UBSan 干净
- [ ] `tests/` 覆盖上表 6 个场景
- [ ] 能讲清为什么 `QueryResult` 里存 `shared_ptr<vector<string>>` 而不是 `vector<string>`
- [ ] 能画出 `TextQuery` 与 `QueryResult` 的引用关系图（谁拥有数据、谁只是引用）
- [ ] 连续查询不重复建索引

## 提示（先别看）

??? tip "卡住再看"
    - 建索引：逐行 `getline` 存进 `vector<string>`，再用 `istringstream` 按空白切分；每个词映射到一个 `set<line_no>`。
    - 分词要「只留字母数字」：自己写个循环判断 `isalnum`，比正则简单。
    - 行号从 1 开始，`set` 自然去重排序；`QueryResult` 里存 `shared_ptr` 给 `set` 和 `file_`，保证 `TextQuery` 析构后结果仍可用。
    - `print` 里用 `(*file_)[line - 1]` 取行内容；注意行号与下标的偏移。
