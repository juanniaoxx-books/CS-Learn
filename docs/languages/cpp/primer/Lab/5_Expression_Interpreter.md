---
title: Lab 5 · 表达式解释器
---

!!! tip "Lab 5 · 表达式解释器"
    **覆盖 §9–§10、§15 ｜ 建议 10–14h ｜ 难度 ★★★★**

    实现一个交互式小解释器：支持变量赋值、四则运算、括号与一元负号，求值并打印结果。练「抽象基类 + 多态 AST + 智能指针容器 + 错误处理」。

## 目标

- 用抽象基类定义 AST 节点，用虚函数做求值（动态绑定）
- 用 `std::unique_ptr` 在容器里保存多态对象，不泄漏
- 报错时能给出位置（第几个字符），而不是只打印 `error`

## 语法（够用版）

```text
program    := statement (';' statement)* ';'?
statement  := IDENT '=' expr | expr
expr       := term (('+' | '-') term)*
term       := factor (('*' | '/') factor)*
factor     := NUMBER | IDENT | '(' expr ')' | '-' factor
```

- `NUMBER` 支持整数与小数；`IDENT` 由字母/下划线开头，后接字母数字下划线。
- 每条 `statement` 求值后打印结果；`IDENT = expr` 把值记入环境（变量表）。
- 未定义变量、除零、语法错误都抛异常，捕获后打印 `error at col N: ...`，然后继续读下一条。

## 需求（必做）

1. 词法分析器 `Lexer`：产出 `Token{kind, text, col}`，跳过空白，遇到非法字符报错。
2. 递归下降 `Parser`：按上面的文法构造 AST；语法错误抛异常（带列号）。
3. AST：
   - 抽象基类 `Expr { virtual double eval(Env&) const = 0; virtual ~Expr() = default; }`；
   - `Number`、`Variable`、`Unary`（负号）、`Binary`（`+ - * /`）；
   - 节点用 `std::unique_ptr<Expr>` 持有子节点。
4. `Env` 用 `std::map<std::string, double>`；变量未定义抛 `UndefinedVariable`。
5. 除零抛 `DivideByZero`。
6. 从 stdin 逐行读；空行忽略；`quit` 退出；EOF 正常退出。

## 进阶（选做）

- 加 `^`（右结合乘方）与比较运算 `==`、`<`（返回 0/1）。
- 加内置函数 `sqrt(x)`、`abs(x)`：解析成 `Call` 节点。
- 加 `let x = ...` 或块作用域；或把 AST 打印出来（括号化表示）用于调试。
- 错误恢复：一条语句出错后，跳到下一个 `;` 继续。

## 接口建议

```cpp
struct Token { enum Kind { NUMBER, IDENT, OP, END } kind; std::string text; int col; };

class Lexer { /* next() -> Token */ };
class Parser { /* parse() -> std::unique_ptr<Expr> */ };

class Expr {
public:
    virtual ~Expr() = default;
    virtual double eval(std::map<std::string, double> &env) const = 0;
};

class Binary : public Expr {
public:
    Binary(char op, std::unique_ptr<Expr> lhs, std::unique_ptr<Expr> rhs);
    double eval(std::map<std::string, double> &env) const override;

private:
    char op_;
    std::unique_ptr<Expr> lhs_, rhs_;
};
```

## 验收用例

| 输入 | 期望 |
|---|---|
| `1 + 2 * 3` | `7` |
| `(1 + 2) * 3` | `9` |
| `-2 * -3` | `6` |
| `x = 4; y = x * x; y + 1` | `4`、`16`、`17` |
| `1 / 0` | `error at col 1: divide by zero`，程序不退出 |
| `x + 1`（x 未定义） | `error ... undefined variable x` |
| `1 +` | 语法错误，报列号 |
| 输入 `quit` | 正常退出，退出码 0 |

## 验收清单

- [ ] `-Wall -Wextra -Werror` 零警告，ASan/UBSan 干净
- [ ] 上表 8 个用例全部通过，错误信息含列号
- [ ] 能讲清 `Expr` 为什么需要虚析构函数
- [ ] 能画出 `(1 + 2) * 3` 的 AST 图，并说明它的求值顺序
- [ ] `Parser` 里没有 `new`（全部 `std::make_unique`）

## 提示（先别看）

??? tip "卡住再看"
    - 先写 `Lexer` 并给它写测试：`"1 + 2*3"` 应产出 5 个 token，列号从 0 或 1 起固定一种。
    - 递归下降照文法抄：`parseExpr` → `parseTerm` → `parseFactor`；每个函数只负责一层。
    - `Binary` 保存 `char op_` 与两个 `unique_ptr`；`eval` 里先算左右再按 `op_` 分支，除零时 `throw`。
    - 环境用引用传进 `eval`，这样赋值语句才能修改它；`Parser` 不要求值，只建树。
