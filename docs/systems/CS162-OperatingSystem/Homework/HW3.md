---
title: "HW 3 · HTTP（Web 服务器与代理）"
---

# HW 3: HTTP

!!! info "原文与说明"
    本文是 [CS 162 HW 3: HTTP](https://cs162.org/static/hw/hw-http/) 的中文翻译。
    原文由 HTTP 主页与 Background / Tasks / Socket / GET request / Proxy / Servers / Performance / Submission
    等页面组成，此处按官方侧边栏顺序合并为一篇，逐节对应，未删减任何小节、清单项、表格行、示例报文与代码块。
    代码、命令、函数名、头文件名、命令行参数与 URL 保持原样；站内相对链接已补全为 cs162.org 绝对地址，
    图片同样使用绝对 URL。
    原文版权归 CS 162 staff 所有。

!!! abstract "这个作业要做什么"
    - 用 C 实现一个符合 **HTTP 1.0** 的 Web 服务器（`httpserver`），只处理 `GET` 请求：读取并解析请求报文，再返回带正确响应头与响应体的响应报文。
    - 通过 HTTP 响应头提供功能：正确设置 `Content-Type`、`Content-Length`；为不存在的文件返回 `404 Not Found`。
    - 为目录请求生成 HTML 目录列表（类似 `ls -1`），并在目录含 `index.html` 时直接返回该文件；同时实现**代理模式**，把请求转发给上游 HTTP 服务器并支持同一连接上的多个请求/响应。
    - 实现另外三种服务器：`forkserver`（多进程）、`threadserver`（每连接一线程）、`poolserver`（线程池 + 工作队列）。
    - 用 Apache 基准测试工具 `ab` 对四种服务器做负载测试，记录并解释平均每请求耗时的变化。
    - 提交方式：把改动推送到你的仓库（push 会触发自动评分器）。

!!! warning "开始前请记住"
    - **必须使用 `read` 和 `write` 系统调用**读写文件与套接字。任何用 `fread` / `fwrite` 的实现都**不得分**（纯粹出于教学目的：我们希望你能体会到底层 I/O 可能一次并不处理完所有请求的字节）。
    - 代理任务中**不要**使用 `select`、`fcntl` 之类的多路复用手段，请用 `pthreads`（两个方向各一个线程）。
    - 代码中**不要**留下多余的或调试用的打印语句，它们会干扰自动评分器。
    - 0–1023 是「保留」端口，只有 root 用户才能 `bind`；想用这些端口就得以 root 运行服务器。
    - `httpserver` 只会处于**文件模式**或**代理模式**之一，不会同时做两件事。
    - 从 `handle_files_request` 返回前记得关闭客户端套接字；进程/线程服务器中，父进程与子进程都要正确关闭套接字。

<!-- 原文页面：./ -->

## 概述（Introduction）

超文本传输协议（Hypertext Transport Protocol，HTTP）是当今互联网上最常用的应用层协议。与许多网络协议一样，HTTP 采用客户端-服务器模型（client-server model）。HTTP 客户端打开一条到 HTTP 服务器的网络连接，并发送一条 HTTP **请求报文**（request message）。随后，服务器回复一条 HTTP **响应报文**（response message），其中通常包含客户端所请求的某个资源（例如文件、文本、二进制数据）。

在这个作业中，你将实现一个处理 HTTP `GET` 请求的 HTTP 服务器。你要通过 HTTP 响应头（response header）来提供功能，添加对 HTTP 错误码的支持，用 HTML 生成目录列表，并实现一个 HTTP 代理（proxy）。请求头与响应头都必须符合[此处](http://www.w3.org/Protocols/HTTP/1.0/spec.html)的 HTTP 1.0 协议规范。

---

### 准备（Getting started）

先登录你的开发环境，然后拉取起始代码。

```
cd ~/code/personal/
git pull staff main
cd hw-http 
```

---

<!-- 原文页面：docs/background/ -->

## 背景（Background）

下面是你将要实现的 HTTP 服务器的一些基础知识。

### HTTP 请求报文的结构（Structure of an HTTP request）

HTTP 请求报文的格式是：

- 一条 HTTP 请求行（request line），包含方法（method）、请求 URI（request URI）与 HTTP 协议版本
- 零条或多条 HTTP 头部行（header line）
- 一个空行（即单独一个 CRLF）

HTTP 中使用的行结束符是 [CRLF](https://developer.mozilla.org/en-US/docs/Glossary/CRLF)，在 C 中表示为 `\r\n`。

下面是一条由 Google Chrome 浏览器发给运行在 localhost（`127.0.0.1`）8000 端口上的 HTTP Web 服务器的示例请求报文（其中的 CRLF 用转义序列写出）：

!!! example "示例：Chrome 发出的 HTTP 请求报文"
    ```
    GET /hello.html HTTP/1.0\r\n
    Host: 127.0.0.1:8000\r\n
    Connection: keep-alive\r\n
    Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8\r\n
    User-Agent: Chrome/45.0.2454.93\r\n
    Accept-Encoding: gzip,deflate,sdch\r\n
    Accept-Language: en-US,en;q=0.8\r\n
    \r\n
    ```

!!! note "译者注"
    第一段的第三条列表项在原文页面（HTML）中写作「A blank line (i.e. a CRLF by itself)」，即请求报文的结尾是一个**空行**；
    也就是说，最后一行 `\r\n` 是「头部结束」的标记，而不是某条头部的内容。请务必把这一细节实现正确，否则解析会卡在等头部结束上。

头部行提供关于该请求的信息。想更深入地理解，可以[打开浏览器的开发者工具](https://support.airtable.com/docs/airtable-resources-for-developers#how-to-open-the-developer-console)，点击「Network」标签页，看看你在请求任意网页时发出的头部。下面是一些 HTTP 请求头类型：

- **Host**：包含该 HTTP 请求 URL 中的主机名部分（例如 `inst.eecs.berkeley.edu` 或 `127.0.0.1:8000`）
- **User-Agent**：标识 HTTP 客户端程序，形式为 `Program-name/x.xx`，其中 `x.xx` 是程序的版本号。在上面的示例中，Google Chrome 浏览器把 User-Agent 设为 `Chrome/45.0.2454.93`（或者说，至少在 Web 早期是这个思路。如今 User-Agent 大体上是一团难以理解的乱麻。如果你好奇为什么会这样，[它背后的历史](https://webaim.org/blog/user-agent-string-history/)挺有意思的）。

### HTTP 响应报文的结构（Structure of an HTTP response）

HTTP 响应报文的格式是：

- 一条 HTTP 响应状态行（status line），包含 HTTP 协议版本、状态码（status code），以及该状态码的人类可读描述
- 零条或多条 HTTP 头部行
- 一个空行（即单独一个 CRLF）
- 该 HTTP 请求所要求的响应体（body，即内容）

下面是一个状态码为 200、响应体为一个 HTML 文件的示例响应（其中的 CRLF 用转义序列写出）：

!!! example "示例：200 OK 响应报文（body 是 HTML 文件）"
    ```
    HTTP/1.0 200 OK\r\n
    Content-Type: text/html\r\n
    Content-Length: 84\r\n
    \r\n
    <html>\n
    <body>\n
    <h1>Hello World</h1>\n
    <p>\n
    Let's see if this works\n
    </p>\n
    </body>\n
    </html>\n
    ```

#### 状态行（Status lines）

典型的状态行可以是 `HTTP/1.0 200 OK`（如上面的示例）、`HTTP/1.0 404 Not Found` 等。

状态码是一个三位整数，其中第一位标识响应的总体类别。（如有好奇，更多信息见[这里](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status)。）

- 1xx 仅表示一条信息性消息
- 2xx 表示成功
- 3xx 把客户端重定向到另一个 URL
- 4xx 表示客户端出错
- 5xx 表示服务器出错

#### 头部行（Header lines）

头部行提供关于响应的信息。下面是一些 HTTP 响应头类型：

- **Content-Type**：响应所附带数据的 MIME 类型，例如 `text/html` 或 `text/plain`
- **Content-Length**：响应体的字节数

### 服务器概览（Server outline）

从网络角度看，你的基础 HTTP Web 服务器应当实现以下步骤。

1. 创建一个监听套接字（listening socket），并把它绑定到一个端口
2. 等待客户端连接到该端口
3. 接受（accept）该客户端，取得一个新的连接套接字
4. 读入并解析 HTTP 请求
5. 做两件事之一（由命令行参数决定）：
    - 从本地文件系统提供一个文件，或者返回 `404 Not Found`
    - 把请求代理到另一个 HTTP 服务器。使用代理时，HTTP 服务器把请求流式转发给远端 HTTP 服务器（即代理），代理返回的响应再回送给客户端。

    ![HTTP 代理示意图](https://cs162.org/static/hw/hw-http/assets/images/http_proxy_diagram.png)

    `httpserver` 会处于**文件模式**或**代理模式**之一；它不会同时做这两件事。

6. 把恰当的 HTTP 响应头与所附文件/文档（或一条错误消息）回送给客户端

骨架代码已经实现了第 2–4 步。

#### 用法（Usage）

下面说明如何在 shell 中调用 `http_server`。参数解析这一步已经为你实现好了：

```
./httpserver --help
Usage: ./httpserver --files any_directory_with_files/ [--port 8000 --num-threads 5]
       ./httpserver --proxy inst.eecs.berkeley.edu:80 [--port 8000 --num-threads 5]
```

可用的选项有：

`--files`

> 选择一个用于提供文件的目录。你应当从 `hw-http/` 目录中提供文件（例如，如果你当前就在 `hw-http/` 目录下，直接使用 `--files www/` 即可）。

`--proxy`

> 选择一个要代理的「上游」HTTP 服务器。该参数可以在冒号后带端口号（例如 `inst.eecs.berkeley.edu:80`）。若未指定端口号，默认端口是 80。

`--port`

> 选择 HTTP 服务器监听入站连接所用的端口。文件模式与代理模式下都会用到。若未指定端口号，默认端口是 8000。如果你想使用 0 到 1023 之间的端口号，就需要以 root 身份运行 HTTP 服务器。这些端口是「保留」端口，只能由 root 用户绑定。你可以这样运行：`sudo http_server_rs --port PORT --files www/`。

`--num-threads`

> 指示线程池中能够并发服务客户端请求的线程数量。这个参数最初并未被使用，如何正确使用它由你决定。

运行 `make` 会得到 4 个可执行文件：`httpserver`、`forkserver`、`threadserver` 和 `poolserver`。

#### 如何测试你的服务器（How to test your server）

要测试服务器，你至少需要两个不同的终端，且两者都通过 `ssh` 连到工作区（Workspace）。用 `tmux` 来完成这件事会更方便，但并非必需。

在其中一个终端里，你应当启动服务器，这样它才能开始监听连接。为此可以运行 `./httpserver --files www`。你可以用上面的标志修改这条命令，也可以修改 `--files` 标志的参数。另外，一旦其他类型的服务器实现完毕，你就需要根据想测试哪种服务器来选择相应的可执行文件。

!!! note "提示"
    如上所述，你可以用 `--port` 标志指定服务器监听连接所用的端口。如果上面这条基本命令出了问题，可以试着用 `--port` 标志换一个端口。如果问题依旧，请看下面的「故障排查」一节。

在另一个终端里，你应当能使用下面看到的某条 `curl` 命令。这会向你在另一个终端里启动的服务器发送一个请求。

#### 访问你的服务器（Accessing your server）

要运行服务器，你应当先 `ssh` 进入工作区，然后按所示命令执行。

你可以用 `curl` 程序发送 HTTP 请求。使用 `curl` 的一个例子是：

```
curl -v http://0.0.0.0:8000/
curl -v http://0.0.0.0:8000/index.html
curl -v http://0.0.0.0:8000/path/to/file
```

你也可以用 netcat（`nc`）直接在网络套接字上打开一条到 HTTP 服务器的连接，然后手敲你的 HTTP 请求（或者把它从文件里管道输入）。

```
> nc -v 0.0.0.0 8000
Connection to 0.0.0.0 8000 port [tcp/*] succeeded!
> (Now, type out your HTTP request here.)
```

完成 [GET 请求（目录）](https://cs162.org/static/hw/hw-http/docs/tasks/get_request/#get-request-directories)任务之后，你就可以通过 Web 浏览器访问自己的 HTTP 服务器了。你需要在执行 `ssh` 进入工作区时，用[端口转发（port forwarding）](https://www.ssh.com/academy/ssh/tunneling-example?hs_amp=true)把本地机器配置成能把连接隧道到工作区。下面给出了一个典型的端口转发命令的示例。

```
ssh -L local_port:destination_server_ip:remote_port ssh_server_hostname
```

此时你应当从自己的本地机器执行该命令，命令大致如下：

```
ssh -L 8000:127.0.0.1:8000 workspace
```

!!! note "提示"
    如果你本机已经在用 8000 端口，就得另选一个端口来隧道连接。任何大于 1024 的端口应该都能用。

配置好隧道之后，你应当可以在浏览器里用 localhost 连接加上你为隧道所选的那个端口来访问它。

![HTTP 服务器访问成功](https://cs162.org/static/hw/hw-http/assets/images/http_server_success.png)

#### 故障排查（Troubleshooting）

**Failed to bind on socket: Address already in use**

> 这意味着后台已经有一个 `httpserver` 在运行。如果你的代码泄漏了仍持有套接字的进程，或者你断开了与工作区的连接却从未关闭 `httpserver`，就可能出现这种情况。你可以通过运行 `pkill -9 httpserver` 来修复。如果还不行，可以通过 `--port` 指定另一个端口。

**Failed to bind on socket: Permission denied**

> 如果你使用小于 1024 的端口号，就可能收到这个错误。只有 root 用户才能使用「知名」端口（编号 1 到 1023），所以你应当选择更大的端口号（1024 到 65535）。

---

<!-- 原文页面：docs/tasks/ -->

## 任务（Tasks）

本作业你需要实现以下任务（原文此页只包含任务索引，下面按同一顺序展开为后续章节）：

- [Socket（套接字）](https://cs162.org/static/hw/hw-http/docs/tasks/socket/)
- [GET 请求（GET request）](https://cs162.org/static/hw/hw-http/docs/tasks/get_request/)
- [代理（Proxy）](https://cs162.org/static/hw/hw-http/docs/tasks/proxy/)
- [服务器种类（Servers）](https://cs162.org/static/hw/hw-http/docs/tasks/servers/)
- [性能（Performance）](https://cs162.org/static/hw/hw-http/docs/tasks/performance/)

---

<!-- 原文页面：docs/tasks/socket/ -->

## Socket（套接字）

在 `serve_forever` 函数中完成服务器套接字的建立。

- 用 `bind` 系统调用把套接字绑定到命令行指定的 IPv4 地址与端口（即 `server_port`）。
- 之后用 `listen` 系统调用开始监听入站客户端。在此阶段，`listen` 的 `backlog` 参数取 1024 就足够了。在[性能（Performance）](https://cs162.org/static/hw/hw-http/docs/tasks/performance/)部分做负载测试时，你可以调整这个值，并说明它如何影响服务器性能。

完成这部分后，`curl` 应该输出「Empty reply from server」。

!!! note "译者注：自查"
    此时你的服务器还不会回应任何内容，所以 `curl` 报「Empty reply from server」**恰恰是正确结果**：
    它说明 TCP 连接已经建立、`bind` 与 `listen` 都已生效，只是连接被（或未被）处理后就关闭了。
    如果 `curl` 报的是「Connection refused」，那就是端口没绑上或没在监听。

---

<!-- 原文页面：docs/tasks/get_request/ -->

## GET 请求（GET request）

### 文件（Files）

实现 `handle_files_request`，处理针对文件的 HTTP `GET` 请求。你需要相应地调用 `serve_file`。你还应能处理对文件目录下子目录中文件的请求（例如 `GET /images/hero.jpg`）。

- 如果 `path` 所指的文件存在，就对其调用 `serve_file`：读取文件内容并写入客户端套接字。
    - 确保设置正确的 `Content-Length` HTTP 头。该头的值应当是 HTTP 响应体的字节大小。例如 `Content-Length: 7810`。你可以用 `snprintf` 把整数转换成字符串。
    - 本作业必须使用 `read` 与 `write` 系统调用。任何使用 `fread` 或 `fwrite` 的实现都拿不到分。这纯粹是出于教学目的：我们希望你能习惯「底层 I/O 可能并不会一次完成所请求的全部字节」这件事。
- 否则，向客户端返回一个 `404 Not Found` 响应（HTTP body 可选）。HTTP 请求过程中可能出很多错，但我们只期望你支持「文件不存在」时的 `404 Not Found` 错误消息。

完成这部分后，`curl` `index.html` 应当输出 `index.html` 文件的内容。

!!! warning "别用 `fread` / `fwrite`"
    `fread` / `fwrite` 是缓冲 I/O，会掩盖「一次 `read`/`write` 可能只处理部分字节」的事实。
    本作业要求你用 `read` / `write` 手写循环处理短读与短写，否则该部分的实现不得分。

### 目录（Directories）

实现 `handle_files_request`，同时处理针对文件与目录的 HTTP `GET` 请求。

- 现在你需要判断 `handle_files_request` 中的 `path` 指的是文件还是目录。`stat` 系统调用以及 `S_ISDIR` 或 `S_ISREG` 宏对此很有用。判断出 `path` 是文件还是目录之后，你需要相应地调用 `serve_file` 或 `serve_directory`。
- 如果该目录包含 `index.html` 文件，就返回 `200 OK` 以及 `index.html` 文件的完整内容。你不能假定目录请求的查询串一定带结尾斜杠。
    - `libhttp.c` 中的 `http_format_index` 函数可能有用。
- 如果该目录不含 `index.html` 文件，则返回一个 HTML 页面，其中包含指向该目录下所有直接子项的链接（类似 `ls -1`），**以及一个指向父目录的链接**。
    - `libhttp.c` 中的 `http_format_href` 函数可能有用。
    - 要列出目录内容，比较好用的函数是 `opendir` 和 `readdir`。
- 如果该目录不存在，向客户端返回 `404 Not Found` 响应。
- 你不需要担心链接里多出来的斜杠（例如 `//files///a.jpg` 完全没问题）。文件系统与你的 Web 浏览器都能容忍它。
- 除了文件与目录之外，你不需要处理其他文件系统对象（也就是说，不需要处理符号链接、管道或特殊文件）。
- 记得在从 `handle_files_request` 函数返回之前关闭客户端套接字。
- 尽可能抽取辅助函数来复用相似代码。这会让你的代码更容易调试！

完成这部分后，`curl` 根目录 `/` 应当输出 `index.html` 文件的内容。自动评分器上 Basic Server 的所有测试都应该通过。

!!! example "译者注：目录请求的处理路径（按原文要点整理）"
    ```
    收到请求              GET /images/ HTTP/1.0
    ↓ 拼接文件系统路径     <--files 目录>/images
    ↓ stat                S_ISDIR 为真 → 目录
    ↓ 尝试 index.html     <--files 目录>/images/index.html 存在？
    ↓ 存在                200 OK + Content-Type: text/html + Content-Length + index.html 全文
    ↓ 不存在              200 OK + 生成的 HTML：每个直接子项一条 <a href>，外加一条指向父目录的链接
    ↓ 目录本身不存在       404 Not Found
    ```

---

<!-- 原文页面：docs/tasks/proxy/ -->

## 代理（Proxy）

实现 `handle_proxy_request`，把 HTTP 请求代理到另一个 HTTP 服务器。连接建立部分的代码我们已经替你写好了。你应当阅读并理解它，但不需要修改它。

以下部分是已经实现好的。

- 我们使用 `--proxy` 命令行参数的值，其中包含上游 HTTP 服务器的地址和端口号。这两个值存放在全局变量 `server_proxy_hostname` 和 `server_proxy_port` 中。
- 我们对服务器代理主机名做一次 DNS 查询，这会查出该主机名对应的 IP 地址（参见 `gethostbyname`）。
- 我们创建一个网络套接字，并把它连接到从 DNS 得到的 IP 地址上。参见 `socket` 与 `connect`。
- `htons` 用于设置套接字的端口号（x86 内存中的整数是小端序，而网络相关的部分期望大端序）。另外注意，HTTP 是一个 `SOCK_STREAM` 协议。

以下是需要你负责的部分。

- 等待两个套接字（HTTP 客户端的 fd 与目标 HTTP 服务器的 fd）上出现新数据。数据到达时，你应当立即把它读入缓冲区，然后写入另一个套接字。你本质上是在 HTTP 客户端与目标 HTTP 服务器之间维护双向通信。**你的代理必须支持多个请求/响应**。
    - 这比写入一个文件或从 `stdin` 读取要棘手，因为你并不知道双向流的哪一端会先写数据，也不知道对方在收到响应之后是否还会继续写更多数据。在代理模式下，你会发现在同一条连接内会发送多个 HTTP 请求/响应；而不像你的 HTTP 服务器那样，每条连接只需要支持一个请求/响应。
    - 这个任务你应当使用 `pthreads`。可以考虑用两个线程来促成双向通信，一个从 A 到 B，另一个从 B 到 A。
    - **不要**使用 `select`、`fcntl` 之类的手段。我们以前学期确实推荐过这种做法，但后来发现这种方式太容易让人困惑。
- 如果任一方向的套接字关闭，通信就无法继续，所以你应该关闭两个套接字以终止该连接。

完成这部分后，自动评分器上所有 Proxy 测试都应该通过。

!!! note "译者注：调试思路"
    代理最常见的问题是「只转发了第一个响应就卡住」。原因往往是：你只做了一次「读客户端 → 写上游 → 读上游 → 写客户端」的往返，
    而代理连接是长连接，客户端（或浏览器）会在同一条连接上继续发请求。用两个线程各管一个方向，任一端 `read` 返回 0
    （对端关闭）时关闭双方套接字，是最符合原文建议的实现。

---

<!-- 原文页面：docs/tasks/servers/ -->

## 服务器种类（Servers）

在这一节中，你将实现若干不同的服务器。借助条件编译预处理指令（即 `#ifdef` 指令），在这些不同的服务器里我们只需要改变调用请求处理函数（request handler）的方式。

### Fork 服务器（Fork server）

实现 `forkserver`。你不需要写太多新代码。

- 子进程应当用客户端套接字 fd 调用 `request_handler`。在提供完一个响应之后，子进程会终止。
- 父进程会继续监听并接受入站连接。它不会等待子进程。
- 记得在父进程与子进程中都要恰当地关闭套接字。

### 线程服务器（Thread server）

实现 `threadserver`。

- 创建一个新的 `pthread` 来向客户端发送恰当的响应。
- 原来的线程继续监听并接受入站连接。它**不会**与新线程 join。

### 线程池服务器（Pool server）

实现 `poolserver`。

- 你的线程池应当能恰好并发服务 `--num-threads` 个客户端，不能更多。注意我们的程序中通常使用 `--num-threads + 1` 个线程。原来的那个线程负责在 `while` 循环中接受客户端连接，并把相应的请求派发给线程池中的线程去处理。
- 先看 `wq.h` 中的函数。
    - 原来的线程（也就是你启动 `httpserver` 程序时用的那个线程）应当把从 `accept` 得到的客户端套接字文件描述符用 `wq_push` 推入 `wq_t work_queue`；该队列在 `httpserver.c` 顶部声明、在 `wq.h` 中定义。
    - 然后，线程池中的线程应当用 `wq_pop` 取出下一个要处理的客户端套接字文件描述符。
- 你需要让服务器创建 `--num-threads` 个新线程，它们会在循环中不断做下面的事：
    - 以阻塞方式调用 `wq_pop`，取下一个客户端套接字文件描述符。
    - 成功弹出一个待服务的客户端套接字 fd 之后，调用恰当的请求处理函数来处理该客户端请求。

---

<!-- 原文页面：docs/tasks/performance/ -->

## 性能（Performance）

对 `httpserver`、`forkserver`、`threadserver` 和 `poolserver` 做测试、测量，并对它们的性能作出评论。我们会用 Apache HTTP 服务器基准测试工具（简称 `ab`）对每种服务器做负载测试。你可以用 `sudo apt-get install -y apache2-utils` 安装 `ab`。

1. 运行 `./httpserver --files www/`。
2. 在另一个终端窗口中，运行 `ab -n 500 -c 10 http://192.168.162.162:8000/`

   这条命令发出 500 个请求，并发级别为 10（意味着一次派出 10 个请求）。读 `man ab` 了解更多关于该工具的信息。你可以在终端里输入「man ab」，也可以用你喜欢的搜索引擎。不过请注意，把「man ab」输入 Google 也会给你一堆轮廓分明的男性腹肌图片；请自行斟酌。

   注意 `ab` 会输出每个请求的平均耗时。记下这个值，并评论当我们改变服务器**处理请求的方式**时它会如何变化。

3. 用 `ab` 对 `forkserver`、`threadserver` 和 `poolserver` 做负载测试。调整 `n` 和 `c` 两个变量，以及 `poolserver` 中线程池的大小，多玩玩看。

你不再需要在 Gradescope 上回答这些问题了，但请测试并思考下面这些问题！

!!! question "自检问题"
    1. 对 `httpserver` 跑 `ab`。当 `n` 与 `c` 变大时会发生什么？
    2. 对 `forkserver` 跑 `ab`。当 `n` 与 `c` 变大时会发生什么？把结果与上一问的答案作比较。
    3. 对 `threadserver` 跑 `ab`。当 `n` 与 `c` 变大时会发生什么？把结果与前面几问的答案作比较。
    4. 对 `poolserver` 跑 `ab`。当 `n` 与 `c` 变大时会发生什么？把结果与前面几问的答案作比较。

!!! note "译者注：测量建议"
    - 每次只改一个变量：先固定 `-c 10` 把 `-n` 从 100 加到 5000，再固定 `-n` 把 `-c` 加到 100，观察平均每请求耗时与失败请求数的变化。
    - 关注 `ab` 输出中的 `Time per request`（含并发与不含并发两个值）、`Requests per second`、`Failed requests`。
    - 单进程单线程的 `httpserver` 在 `c` 增大时会把请求排队，吞吐受限于串行处理；`forkserver` 的 `fork` 开销大但隔离好；
      `threadserver` 创建线程比 `fork` 便宜，但连接一多线程数就爆炸；`poolserver` 用固定大小的池把并发限制住，通常在高并发下最稳。
      这些都是**你需要用自己的测量数据去验证**的假设，不是原文结论。

---

<!-- 原文页面：docs/submission/ -->

## 提交（Submission）

要提交并推送到自动评分器，把改动推送到你的仓库即可。这会触发自动评分器；除非你在用缓交日（slip days），那样的话你需要手动运行自动评分器。你应该会在几分钟内收到自动评分器发来的邮件。如果你在半小时内没有收到自动评分器的邮件，请通过 Ed 上的私密帖通知 staff。你的代码不应包含多余的或调试用的打印语句，因为这会干扰自动评分器。

---

## 原文页面索引

1. [HW 3: HTTP](https://cs162.org/static/hw/hw-http/) — 主页（Introduction / Getting started）
2. [Background](https://cs162.org/static/hw/hw-http/docs/background/) — HTTP 请求与响应报文结构、状态行、头部行、服务器概览、用法、测试、访问、故障排查
3. [Tasks](https://cs162.org/static/hw/hw-http/docs/tasks/) — 任务索引
4. [Socket](https://cs162.org/static/hw/hw-http/docs/tasks/socket/) — `serve_forever` 中的 `bind` 与 `listen`
5. [GET request](https://cs162.org/static/hw/hw-http/docs/tasks/get_request/) — 文件与目录请求
6. [Proxy](https://cs162.org/static/hw/hw-http/docs/tasks/proxy/) — `handle_proxy_request` 与双向转发
7. [Servers](https://cs162.org/static/hw/hw-http/docs/tasks/servers/) — Fork / Thread / Pool 服务器
8. [Performance](https://cs162.org/static/hw/hw-http/docs/tasks/performance/) — 用 `ab` 做负载测试
9. [Submission](https://cs162.org/static/hw/hw-http/docs/submission/) — 提交与自动评分器
