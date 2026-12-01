---
title: "HW 0 · Introduction（环境、工具与 GDB）"
---

# HW 0: Introduction to CS 162

!!! info "原文与说明"
    本文是 [CS 162 HW 0: Introduction to CS 162](https://cs162.org/static/hw/hw-intro/) 的中文翻译。
    原文由 Introduction / Setup（含 Docker Workspace setup、GitHub and the autograder、Workspace Configuration、Editing code、Autograder、Debugging git issues）/ Tools / Counting words / User limits / GDB basics / From source code to executable / Submission 共 14 个页面组成，此处按官方侧边栏顺序合并为一篇，逐页对应。
    代码、命令、路径、环境变量与 URL 保持原样；原文中的站内相对链接已补全为 `https://cs162.org/...` 下的绝对地址。如与英文原文有出入，以英文原文为准。
    原文版权归 CS 162 staff 所有。

!!! abstract "这个作业要做什么"
    - 装好并进入 **Docker 工作区**（Docker Workspace），配好 Git 与 SSH，把代码推到自己的私有仓库。
    - 在自动评分器（autograder）上注册 GitHub 账号，并理解「它只用来评分，不用来测试」。
    - 用 C 写一个词频统计程序 `words`：总词数 + 词频，支持多文件与 `stdin`，并做好错误处理。
    - 用 `getrlimit` 改写 `limits.c`，让它打印真实的栈大小、进程数上限与文件描述符上限。
    - 在 GDB 里走完 `map` 程序的 25 步 walkthrough（含 `recur` 递归调用与栈帧追踪）。
    - 读懂「从源码到可执行文件」的预处理、编译、汇编、链接四个阶段，并回答该节书面题。
    - 把代码 push 到 `personal main`，书面答案交到 Gradescope。

!!! warning "开始前请记住"
    - **必须**先按 [Docker 工作区设置](https://cs162.org/static/hw/hw-intro/docs/setup/docker-workspace/) 的说明操作，才能进入 [工作区配置](https://cs162.org/static/hw/hw-intro/docs/setup/workspace-config/)。
    - 课程作业一律用 staff 提供的**私有**仓库；**不得**用你自己的公开仓库存代码，也不得使用网上找到的解答。
    - 每学期的 Workspace 可能有较大变化，**不要**沿用上学期的镜像。
    - 只有 `main` 分支上的代码会被评分；其他分支可以随便建、随便用。
    - 自动评分器**只用于评分**，不是你的测试环境；测试请在本地做。
    - 提交到 Gradescope 的书面答案既不会显示在 autograder 里，也不由它批改。

<!-- 原文页面：./ -->
## 概述（Introduction）

本学期你将使用各种工具来提交、构建与调试代码。本作业的目的，就是帮你尽快上手其中一部分工具。

<!-- 原文页面：docs/setup/ -->
## 环境配置（Setup）

原文此页本身只有一个目录，列出下面 6 个子页面（顺序与官方侧边栏一致）：

- [Docker 工作区设置（Docker Workspace setup）](https://cs162.org/static/hw/hw-intro/docs/setup/docker-workspace/)
- [GitHub 与自动评分器（GitHub and the autograder）](https://cs162.org/static/hw/hw-intro/docs/setup/github/)
- [工作区配置（Workspace Configuration）](https://cs162.org/static/hw/hw-intro/docs/setup/workspace-config/)
- [编辑代码（Editing code）](https://cs162.org/static/hw/hw-intro/docs/setup/code/)
- [自动评分器（Autograder）](https://cs162.org/static/hw/hw-intro/docs/setup/autograder/)
- [排查 git 问题（Debugging git issues）](https://cs162.org/static/hw/hw-intro/docs/setup/git-debug/)

<!-- 原文页面：docs/setup/docker-workspace/ -->
### Docker 工作区设置（Docker Workspace setup）

我们准备了一个 Docker 工作区（Docker Workspace），其中预装并配置好了运行与测试本课程代码所需的全部开发工具。课程后面会讲到虚拟机（virtual machine）；现在你可以把它理解成「用软件模拟出来的真实硬件」。

在进入 [工作区配置（Workspace Configuration）](https://cs162.org/static/hw/hw-intro/docs/setup/workspace-config/) 之前，你**必须**先按本页的说明操作。

如果你需要一台可用的电脑，请联系 [STEP](https://studenttech.berkeley.edu/step)。

#### 前置条件（Prerequisites）

Docker 是一个跨平台的容器（container）管理工具。你可以用 Docker 下载并运行我们为本课程准备的工作区。课程的工作区每个学期都可能有显著变化；**不要**使用上学期的版本。

首先，你需要在你的机器上下载并安装 Docker，才能访问该工作区。可以通过下面两种方式之一完成。

（推荐）从 [Docker 官网](https://docs.docker.com/desktop/) 下载 Docker Desktop 应用；（或者）同时下载 [Docker Engine](https://docs.docker.com/engine/) 与 [Docker Compose](https://docs.docker.com/compose/)。

#### 开始（Getting Started）

好消息是，我们已经为 ARM 与 x86 两种机器都构建好了镜像（托管在 [Docker Hub](https://hub.docker.com/r/cs162/pintospace) 上）！

安装好 Docker 之后，在你的终端里输入下面的操作，以初始化 Docker 工作区并开启一个 SSH 会话。这些命令会从我们的服务器下载 Docker 工作区并启动它。工作区的下载需要一些时间，并且需要联网。

!!! note "注意 1"
    Docker 命令通常需要 sudo 权限，所以下面的命令你可能需要用 `sudo docker-compose up -d`。另外，视你的 Docker 版本而定，你可能需要用 `docker compose` 而不是 `docker-compose`。

!!! note "注意 2"
    运行 `docker-compose up -d` 之后，你可能会遇到报错 `kex_exchange_identification: Connection closed by remote host`。在终端里运行 `docker-compose down`，然后重新按步骤启动工作区，即可修复。

1. 克隆 [这个 GitHub 仓库](https://github.com/Berkeley-CS162/cs162-workspace)。
2. 进入该仓库：`cd cs162-workspace`
3. 第一次用 `docker-compose up` 运行 Docker Compose。该命令会构建并启动 `docker-compose.yml` 文件中定义的 Docker 容器。如果需要，你可以在这个文件里修改 SSH 使用的端口。

等到终端里出现 “Docker workspace is ready!” 为止。

用 `Ctrl + C` 停止该命令。

1. 用 `docker-compose up -d` 在后台启动容器。这只是在后台启动容器并让它保持运行。如果你用 Docker Desktop，也可以通过它的图形界面来管理。
2. 用 `ssh workspace@127.0.0.1 -p 16222` SSH 进入容器。第一次 SSH 进入时使用密码 `workspace`。
3. 要停止容器，在你**宿主机**的 shell（不是你 ssh 进去的那个 Workspace shell）里运行 `docker-compose down`。你的数据应当仍然保存在隐藏的 `.workspace` 文件夹里，所以你可以随时重启容器，从上次停下的地方继续。

!!! warning "随时把要保留的工作推到 GitHub"
    为安全起见，请始终把你想保留的工作推送到 GitHub！这样一旦出问题，你也可以转到教学服务器上继续工作。

!!! warning "谨慎使用"
    如果确实需要，你可以用 `sudo rm -rf .workspace` 重置工作区。

#### 免密码登录（Avoiding Password Entry）

为了避免每次 SSH 进入容器都要输入密码，请在你的宿主机上执行下面这些额外步骤：

1. 用下面的命令复制你的 SSH 公钥：

    ```
    ssh-copy-id -p 16222 -i ~/.ssh/id_ed25519.pub workspace@127.0.0.1
    ```

    把 `~/.ssh/id_ed25519.pub` 换成你自己的 SSH 公钥路径。

2. 更新 SSH 配置：为了给完整的 SSH 命令起个别名，把下面几行加进你的 `~/.ssh/config` 文件：

    ```
    Host docker162
      HostName 127.0.0.1
      Port 16222
      User workspace
      IdentityFile ~/.ssh/id_ed25519
    ```

现在你就可以享受免密码 SSH 进入 CS162 工作区了：`ssh docker162`

祝编码愉快！

#### （可选）教学机器设置（Instructional machine setup）

**这仅供紧急情况使用，即 Docker 无法工作、或你的机器出了问题。**

要使用 EECS 教学计算机，你首先需要从 [EECS Instructional WebAcct](http://inst.eecs.berkeley.edu/webacct) 申请一个 UNIX 账号，然后用该账号登录一台合适的 EECS 教学计算机（ashby、derby、cedar）。第一次登录时，你应当运行 CS 162 的 setup 脚本，它会加载开发仓库与相关工具。之后你就可以把教学机器当作开发环境使用，用法与虚拟机类似，不过有些功能可能仍然不可用。

在尝试 SSH 之前，务必先连上 [Berkeley VPN](https://security.berkeley.edu/services/bsecure/bsecure-remote-access-vpn)，并选择 “split tunnel” 网关选项。

```
ssh cs162-xxx@ashby.cs.berkeley.edu
. /home/ff/cs162/public/setup
```

你仍然需要按 [工作区配置（Workspace Configuration）](https://cs162.org/static/hw/hw-intro/docs/setup/workspace-config/) 里的步骤来设置 Git、SSH 和你的仓库。

<!-- 原文页面：docs/setup/github/ -->
### GitHub 与自动评分器（GitHub and the autograder）

本课程所有项目和作业的代码提交都通过 GitHub 处理，所以你需要一个 GitHub 账号。我们会为你所有的项目提供私有仓库。**你不得使用自己的公开仓库来存放代码。整个学期中，如果你发现包含 CS 162 解答的仓库，请通知课程 staff。使用你可能在网上找到的解答是不被允许的。请向课程 staff 寻求帮助。你提交的内容应当反映你自己的劳动。**

访问 [cs162.org/autograder](https://cs162.org/autograder) 把你的 GitHub 账号注册到自动评分器上。

<!-- 原文页面：docs/setup/workspace-config/ -->
### 工作区配置（Workspace Configuration）

用 SSH 连接到工作区之后，你应当为你的仓库设置好 Git。

#### Git 姓名与邮箱（Git name and email）

在工作区的根目录下运行下面这些命令，设置用于你所有 Git 提交的姓名与邮箱。务必把 “Your Name” 和 “your email@berkeley.edu” 换成你在自动评分器上使用的姓名与邮箱。

```
git config --global user.name "Your Name"
git config --global user.email "your_email@berkeley.edu"
```

另外，把 Git 配置成从 `staff` 拉取时使用 merge：

```
git config pull.rebase false
```

!!! note "注意"
    请确保你是在克隆下来的仓库里（在我们这里是 `~/code/personal`）运行上面这条命令。如果你想在根目录下运行上面这条命令、并让它对机器上所有仓库生效，请使用 `git config --global pull.rebase false`。

#### SSH 密钥（SSH keys）

为了能从工作区向 GitHub 认证，你需要配置好 SSH 密钥。

```
 ssh-keygen -t ed25519 -C "your_email@example.com"
```

这条命令会生成一个 SSH 密钥。务必把 `your_email@example.com` 换成你自己的邮箱。

把

```
 cat ~/.ssh/id_ed25519.pub
```

的输出，按 [这个页面](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account#adding-a-new-ssh-key-to-your-account) 上的说明添加到你的 GitHub 账号。

#### 仓库（Repositories）

本课程中你可以访问两个私有仓库：一个用于作业的个人仓库，和一个用于项目的组仓库。我们会在 [Berkeley-CS162/student0](https://github.com/Berkeley-CS162/student0/) 发布作业的骨架代码（skeleton code），在 [Berkeley-CS162/group0](https://github.com/Berkeley-CS162/group0/) 发布小组项目的骨架代码。这两个骨架代码仓库已经检出（check out）在你工作区的主目录下，分别位于 `~/code/personal` 和 `~/code/group`。

你会用到 Git 的“远程仓库”（Remotes）功能：从我们的骨架仓库拉取代码（当我们发布新的骨架代码时），以及把代码推送到你的个人仓库和组仓库（当你提交代码时）。你的工作文件存放在工作区内。请通过推送到你的 GitHub 仓库来备份它们。尽早、频繁地保存工作。把一个大功能的实现拆成若干个小的、清晰的提交是好习惯，这也能让你更容易定位 bug 是在代码库历史的哪一个环节引入的。与课程 staff 沟通时，往往需要一起看你仓库里的代码和提交记录。

Git 的 Remotes 功能让你可以把 GitHub 仓库链接到本地 Git 仓库。我们已经为你的个人仓库和组仓库都配置好了一个名为 “staff” 的远程，指向我们在 GitHub 上的骨架代码仓库。现在你要添加自己的远程，指向你的私有仓库，这样才能提交代码。

你在前面注册自动评分器时，应该已经收到了自己私有 GitHub 仓库的链接。在工作区里按下面步骤添加新的远程：

1. 首先，切换到你的个人仓库。

    ```
    cd ~/code/personal
    ```

2. 然后到 GitHub 上访问你的个人仓库，找到 SSH clone URL。它的形式应当是 “git@github.com:Berkeley-CS162/studentX”。

3. 现在添加这个远程：

    ```
    git remote add personal YOUR_GITHUB_CLONE_URL
    ```

4. 你可以查看刚添加的远程的信息：

    ```
    git remote -v
    git remote show personal
    ```

5. 拉取骨架代码、做一次测试提交，然后推送到 `personal main`：

    ```
    git pull staff main
    touch test_file
    git add test_file
    git commit -m "Added a test file."
    git branch -M main
    git push -u personal main
    ```

!!! note "注意"
    运行 `git push` 时你可能会遇到报错 `Unprotected Private Key File`。如果是这样，你需要更新工作区上的文件权限，运行下面这些命令即可。

    ```
    chmod 0700 ~
    chmod 0700 ~/.ssh
    chmod 0600 ~/.ssh/authorized_keys
    ```

本课程中，“main” 是你用来向自动评分器推送代码的默认 Git 分支。你可以创建并使用其他分支，但只有 “main” 分支上的代码会被评分。你应当尽快完成这次测试提交——我们想确认每个人都把这个基础环境搭好了。

- 30 分钟内，你应当会收到自动评分器发来的一封邮件。（如果没有收到，请通过 Ed 通知授课教师。）更多信息见 [cs162.org/autograder](https://cs162.org/autograder)。

<!-- 原文页面：docs/setup/code/ -->
### 在工作区中编辑代码（Editing code in your Workspace）

工作区让你能访问所有需要的本地文件。这样你就可以用宿主机上的文本编辑器编辑代码，同时在工作区内运行 git 命令。这些文件存放在工作区仓库的 `.workspace` 目录下。我们不推荐你直接在宿主机上编辑这些文件，因为可能会遇到不一致的问题。

如果你用 VSCode，可以很方便地用它的 remote ssh 功能连接到工作区。这一过程详见下文。**这是本课程推荐的写代码方式。** 如果你是 vim/emacs 高手，另一种选择就是在 SSH 会话里直接用非图形界面的文本编辑器。你可以自由选择最适合自己的方式。

要远程修改代码，你需要 `ssh` 到那台机器上。Visual Studio Code 有一个很好用的 [远程开发功能](https://code.visualstudio.com/docs/remote/ssh)，能简化通过 `ssh` 开发的过程。要配置它，请按下面步骤操作：

1. 下载并打开 [Visual Studio Code](https://code.visualstudio.com/download)。

2. 打开左侧的 Extensions 标签页，搜索 “Remote - SSH”。下载第一个结果，它应当有几百万次下载。![remote_ssh_extension](https://cs162.org/static/hw/hw-intro/assets/images/remote_ssh_extension.png)

3. 按 `Cmd + Shift + P`，输入 “Remote-SSH: Connect to Host”，选择对应的命令。![remote_ssh_command](https://cs162.org/static/hw/hw-intro/assets/images/remote_ssh_command.png)。然后选择应当出现的 docker 工作区主机。

4. 会打开一个新窗口，左下角有一个醒目的 “Opening Remote” 提示。如果你之前没有把 ssh 公钥复制到工作区，可能需要在文本框里输入工作区密码（“workspace”）。

5. 现在你应该可以编辑任何文件，并与工作区同步了！（可选：在你的 Remote SSH VSCode 实例里安装 C/C++ Extension Pack，以启用代码跳转、警告/错误高亮等有用的 IDE 功能。）

6. 要断开连接，点击窗口左下角的 ssh 标签，会弹出一个选项面板，其中有 “Close Remote Connection”。

#### （不推荐）直接使用工作区的本地文件

1. 切换到工作区所在的目录。（例如 `cd docker`）

2. 进入 `.workspace` 目录

3. 进入 `.workspace` 内的 `code` 目录

现在你应该能看到工作区根目录的内容了。你可以随意用自己最顺手的文本编辑器编辑对应的作业文件。

- 保存文件，大功告成！

<!-- 原文页面：docs/setup/autograder/ -->
### 自动评分器（Autograder）

关于自动评分器的工作方式，有几个重要细节：

- 自动评分器会自动评分你推送到 main 分支的代码，**除非**你正在做的作业是迟交（LATE）状态。

- 迟交的作业只按课程政策页面的规定接受。

- 自动评分器面板上的作业分数就是各作业编码部分的最终成绩，除非因迟交或学术诚信（academic honesty）违规而被扣分。分数按每次作业在自动评分器各次评分构建中取得的**最高分**计算。

!!! warning "自动评分器是用来评分的，不是用来测试的"
    “**The autograder is for grading, not for testing.**” 你应当在本地环境里开发和运行你的测试。大量无谓的自动评分器提交会干扰别人完成工作，而且它的周转时间太慢，不适合用来测试。它提供的是最终确认：你的测试与我们的测试是一致的。

<!-- 原文页面：docs/setup/git-debug/ -->
### 排查 git 问题（Debugging git issues）

- **fatal: not a git repository**

    这说明你在一个不是 git 仓库的目录里使用了 git 命令。请再确认一下你在文档指定的正确目录里。

- **Error: Permission denied (publickey)**

    你大概没有配置正确的密钥。请确认在你运行 git 命令的**同一台**机器上，`~/.ssh/<key_name>.pub` 已被添加到你的 GitHub 账号。如果没有这个文件，请看 [这个页面](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent) 生成一组新的密钥。

    如果你非常确定这些都做过了，试试 `eval "$(ssh-agent -s)"` 和 `ssh-add ~/.ssh/<key_name>`。

- **fatal: Authentication failed for 'https://github.com/...**

    请改用 SSH clone url，而不是 HTTP 的。它应当以 `git@github.com:...` 开头。

<!-- 原文页面：docs/tools/ -->
## 工具（Tools）

在继续之前，我们先短暂休息一下，介绍一些有用的工具，它们很适合放进任何一个系统黑客的工具箱。其中一些（git、make）是**必须**掌握的，因为不懂怎么用它们，你就无法编译/提交代码。另一些如 gdb 或 tmux 则是生产力助推器：一个帮你找 bug，另一个帮你更高效地多任务处理。这些工具在提供的虚拟机上全部预装好了。它们是**必备的**。

!!! tip "关于这一页"
    本文档不会深入讲这些工具怎么用，而是给你一些可以阅读的链接。我们强烈鼓励你去读，尽管对本作业来说并非全部必需。我们保证它们在整个学期都会派上用场。如果你需要额外帮助，随时在 office hours 找任何一位 TA！

!!! note "译者注"
    原文说这些工具「在提供的虚拟机上全部预装好了」。本学期官方环境是 Docker 工作区，工具已预装在 Docker 镜像里；下文出现的「虚拟机（VM）」也按工作区理解即可。

### git

Git 是一个版本控制（version control）程序，帮你跟踪代码。GitHub 只是众多托管代码的服务之一。你可以在自己的电脑上使用 git 而不用 GitHub，但把代码推送到 GitHub 能让你方便地分享代码、与他人协作。

到这里，你在配置仓库时已经用过 git 的基本功能了。但理解 git 的内部工作机制会对你本课程有帮助，尤其是在小组项目里与队友协作时。

如果你从没用过 git，或者想重新学一遍，我们建议你从 [这里](http://git-scm.com/book/en/Getting-Started) 开始。如果你对 git 大致有点概念，我们做的 [这个演示](http://goo.gl/cLBs3D) 和这个 [网站](http://think-like-a-git.net/) 会有助于你更进一步理解它的内部机制。

### make

make 是一个工具，它通过读取名为 Makefile 的文件，从源代码自动构建可执行程序与库；Makefile 指定了如何生成目标程序。它的做法很酷：你在 Makefile 里列出依赖关系，make 只负责遍历依赖图（dependency graph）来构建所有东西。不幸的是，make 的语法相当别扭，如果你没有正确装备自己去理解实际发生了什么，有时会非常让人困惑。

几个不错的教程在 [这里](http://wiki.wlug.org.nz/MakefileHowto) 和 [这里](https://makefiletutorial.com/)。当然还有 GNU 官方文档（虽然可能有点密）在 [这里](http://www.gnu.org/software/make/manual/make.html)。

### man

man —— 用户手册页（user manual pages）—— 真的非常重要。网上有很多资料，但 man 里的文档才是权威的。man 手册页可以在终端里访问。比如，如果你想了解更多关于 `ls` 命令的信息，只需在终端里输入 `man ls`。如果你对某个叫 `fork` 的函数好奇，可以在终端里输入 `man fork` 来了解它。

### gdb

调试 C 程序很难。默认情况下，程序崩溃不会给你漂亮的异常消息或栈回溯（stack trace）。幸运的是，有 GNU Debugger，简称 gdb。如果你用特殊编译选项 `-g` 编译程序，输出的可执行文件就会带有调试符号（debug symbol），从而让 gdb 施展魔法。如果你在 gdb 里运行 C 程序，你不仅能查看栈回溯，还能检查变量、修改变量、暂停代码执行，等等等等！此外，gdb 甚至可以启动新进程、附加（attach）到已有进程上（这在调试 PintOS 时会很有用）。

普通 gdb 的界面非常朴素。所以我们在虚拟机上为你安装了 cgdb，它有语法高亮和另外一些好用的功能。在 cgdb 里，你可以用 `i` 和 `ESC` 在上下两个窗格之间切换。

[这篇](http://www.unknownroad.com/rtfm/gdbtut/gdbtoc.html) 是理解如何使用 gdb 的极佳读物。[官方文档](https://sourceware.org/gdb/current/onlinedocs/gdb/) 也不错，但有点啰嗦。

### tmux

tmux 是一个终端复用器（terminal multiplexer）。它基本上模拟了拥有多个终端标签页的效果，但把它们显示在一个终端会话里。这样就不必开多个标签页分别 ssh 进你的虚拟机了。

你可以用 `tmux new -s <session_name>` 启动一个新会话。

创建新会话后，你看到的只是一个普通的终端。按 `ctrl-b + c` 会新建一个窗口。`ctrl-b + n` 会跳到第 n 个窗口。

`ctrl-b + d` 会让你从 tmux 会话中“分离”（detach）。你的会话仍在运行，你在里面运行的程序也仍在运行。你可以用 `tmux attach -t <session_name>` 恢复会话。最棒的是，即使你退出了原来的 ssh 会话、再用一个新的 ssh 连接进来，这一招依然有效。

[这里](http://danielmiessler.com/study/tmux/) 有一个不错的 tmux 教程，可以帮你上手。

如果你用 macOS 和 iTerm2，可以利用 iTerm2 内置的 tmux 集成：当你 SSH 进入虚拟机后，只要你用 iTerm2 常规的标签/分屏命令（`Cmd+t` 和 `Cmd+d`）新建标签或分屏，它就会自动为你执行相应的 tmux 命令。要使用它，先按 [这些说明](https://iterm2.com/documentation-tmux-integration.html) 启用 iTerm2 的 tmux 集成，然后在 SSH 进入虚拟机后，把下面几行加到 `~/.bashrc` 的末尾。

```
if [ -n "$SSH_TTY" ] && [ -z "$TMUX" ] && shopt -q login_shell
then
tmux -CC new -A -s main
fi
```

下次你 SSH 进入虚拟机时，tmux 集成应当就能生效了。

### vim

vim 是一个很好用的终端文本编辑器，非常值得学习。vimtutor 程序提供了一份出色的、对新手友好的 vim 使用教程。你只需在虚拟机里运行 `vimtutor` 就能打开它（注意：第一次运行时它可能会显示类似 “The file /usr/share/vim/vim80/tutor/tutor.C… does not exist, creating english version…” 的消息——这没关系，耐心等几秒钟教程就会打开）。也有人更喜欢 emacs。无论你选哪个编辑器，你都需要熟练使用一个适合写代码的编辑器。

如果你想用 Sublime Text、Atom、CLion 或其他图形界面文本编辑器，请看 [在你的虚拟机中编辑代码](https://cs162.org/static/hw/hw-intro/docs/setup/code/)，那里说明了如何从宿主机访问虚拟机的文件系统。

### ctags

ctags 是一个让你能轻松浏览大型代码库的工具。由于你会读大量代码，用这个工具能帮你省下很多时间。它的一大功能是让你能跳转到任何符号声明（symbol declaration）处。这个功能加上文本编辑器的「跳回上一个位置」功能，非常强大。

ctags 的安装说明：vim 见 [这里](http://ricostacruz.com/til/navigate-code-with-ctags.html)，Sublime 见 [这里](https://github.com/SublimeText/CTags)。如果你不用 vim 或 Sublime，你的编辑器很可能仍然支持 ctags，只是你可能需要自己搜索安装说明。

<!-- 原文页面：docs/counting-words/ -->
## 统计词频（Counting words）

用 C 编程是 CS 162 的一项非常重要的基础技能。本练习应当确保你对这门语言的基础得心应手。具体来说，你需要熟练使用结构体（struct）、链式数据结构（例如链表）、指针、数组、`typedef` 之类的概念，而 CS 61C 可能只是浅尝辄止地讲过它们。

你要写一个叫 `words` 的程序。`words` 统计（1）单词总数，以及（2）每个单词在一个或多个文件中的出现频率，然后把结果打印到 `stdout`。与现实中大多数 UNIX 工具一样，你的程序应当从命令行参数指定的每个文件中读取输入，并打印累计的词数统计。如果没有提供文件，你的程序应当从 `stdin` 读取。

在 C 里，头文件（后缀为 `.h`）是我们构建抽象（abstraction）的方式。它们定义对象、类型、方法，以及——最重要的——文档。对应的 `.c` 文件提供该抽象的实现。你应当能够只凭头文件写代码，而不去翻看它的实现。

在本作业中，`words/word_count.h` 给出了 `word_count` 结构体的定义，我们会用它作为一个链表来记录一个单词及其出现频率。它已被 `typedef` 成 `WordCount`。这意味着我们不用写出 `struct word_count`，而可以用 `WordCount` 作为简写。头文件还给出了定义在 `words/word_count.c` 中的一组函数。本作业的一部分工作，就是在 `words/word_count.c` 中为这些函数写代码。

我们已经提供了编译好的 `sort_words`，所以你不必写 `wordcount_sort` 函数。不过你可能仍然需要自己写比较函数（即 `wordcount_less`）。`Makefile` 会把它与你的两个目标文件 `words.o` 和 `word_count.o` 链接在一起。

注意 `words.o` 是 ELF 格式的二进制文件。因此你需要在一个能运行 ELF 可执行文件的环境里测试你的程序（例如 CS 162 虚拟机）。Windows 和 OS X **不**使用 ELF，因此不应用来测试。

本节你要修改 `words/main.c` 与 `words/word_count.c`。编辑完这些文件后，`cd` 进入 `words` 目录，在终端里运行 `make`。这会生成 `words` 可执行文件。（记得每次改完代码都要重新运行 `make` 以生成最新的可执行文件。）用这个可执行文件（以及你自己的测试用例）来测试程序的正确性。自动评分器会用一系列测试用例来决定你本节的最终成绩。

下面的示例假设我们有一个名为 `words.txt` 的文件，内容如下：

```
abc def AaA
bbb zzz aaa
a
```

!!! note "注意 1"
    使用 `rewind` 和 `fseek` 这类函数会与 `stdin` 产生一些在本地测试时可能看不出来的问题，所以你的实现中应当避免使用它们。

!!! note "注意 2"
    尽可能使用 `stdio.h` 中合适的宏。这包括 `stdin`/`stdout` 和 `EOF`。

### 总计数（Total count）

你的第一个任务是实现单词总数统计。运行时，`words` 会把统计到的单词总数打印到 stdout。此时你还不需要修改 `word_count.c`。完整实现 `num_words()` 函数，配合对 `main.c` 的适当修改，就够了。

**一个单词被定义为一段连续、长度大于 1 的字母字符。** 所有单词都应转换成小写形式，并按不区分大小写处理。单词的最大长度已经在 `main.c` 开头定义好了。

完成这部分后，运行 `./words words.txt` 应当打印：

```
The total number of words is: 6
```

记得要支持多文件输入和标准输入！运行 `./words words.txt words.txt` 应当打印：

```
The total number of words is: 12
```

要测试从标准输入读取，确认 `./words < words.txt` 打印：

```
The total number of words is: 6
```

最后做一次健全性检查，`printf hi | ./words` 应当打印：

```
The total number of words is: 1
```

### 词频统计（Frequency count）

你的第二个任务是实现词频统计。你的程序应当打印每个不重复的单词以及它出现的次数。输出应按出现频率排序（频率低的在前）。频率相同时用单词的字母序作为并列时的排序依据。`wordcount_sort` 函数已经在 `wc_sort.o` 中为你定义好了。不过你需要在 `main.c` 中实现 `wordcount_less` 函数。

为应对往届学期观察到的一个常见问题，请注意 `wordcount_sort` 可能会使用 `init_words` 来初始化一个空单词链表。请确保你的 `init_words` 有足够的抽象程度，能提供预期的功能。

你需要实现 `word_count.c` 中的函数，以支持这个链表数据结构（即 `WordCount`，也就是 `struct word_count`）。完整实现 `word_count.c` 会有助于你在 `main.c` 中实现 `count_words()`。完成这部分后，运行 `./words -f words.txt` 应当打印：

```
1 abc
1 bbb
1 def
1 zzz
2 aaa
```

!!! tip "提示"
    你可以运行下面这段代码来验证程序的基本功能（但不要把它当作测试规范）：

    ```
    cat <filename> \
    | tr " " "\n" \
    | tr -s "\n" \
    | tr "[:upper:]" "[:lower:]" \
    | tr -d -C "[:lower:]\n" \
    | grep -E ".{2,}" \
    | sort \
    | uniq -c \
    | sort -n
    ```

### 错误处理（Error handling）

在本课程中，你应当养成防御性编程（defensive programming）的习惯。更具体地说，你应当总是加入错误处理代码，使得你的代码在出错时不会 panic 或段错误。

本作业中你要实现若干函数，它们都有文档注释（docstring），说明函数执行过程中出错时你应当返回什么。请确保你在其余代码中调用这些函数时，都检查返回值并妥善处理错误情况。

除了处理错误，在函数开头做参数校验（argument validation）也是很好的习惯。参数校验的一个简单例子是确保指针不是 `NULL`。

下面是几个朴素代码的例子，以及它们妥善处理错误的对应版本。

#### 示例 1（Example 1）

*不带错误处理：*

```
char *new_string(char *str) {
  return strcpy((char *) malloc(strlen(str) + 1), str);
}
```

`malloc` 有可能返回空指针。如果发生了这种情况，我们就会把一个空指针作为目标参数传给 `strcpy`，而 `strcpy` 期望的是一个非空缓冲区。

*带错误处理：*

```
char *new_string(char *str) {
  char *new_str = (char *) malloc(strlen(str) + 1);
  if (new_str == NULL) {
    return NULL;
  }
  return strcpy(new_str, str);
}
```

这里我们明确决定了在 `malloc` 返回空指针时如何处理。由于该函数返回 `char *`，返回 `NULL` 是合理的（注意：在本作业中，我们会明确说明出错时你应当返回什么）。还要注意，这个函数的调用方也应当自己做错误处理，即检查 `new_string` 的返回值是否为 `NULL`。

#### 示例 2（Example 2）

*不带错误处理：*

```
int main(int argc, char *argv[]) {
    FILE *input_file;

    ...

    char *file_name = ...
    input_file = fopen(file_name, "r");

    // Perform some logic using input_file.
}
```

这里我们执行了一些后续任务，隐含地假设 `fopen` 调用成功了、`input_file` 是一个有效的 `FILE *`。但万一 `fopen` 失败了呢？例如，名为 `file_name` 的文件可能不存在。这种情况下 `input_file` 会是 `NULL`。如果我们之后试图解引用 `input_file`，就可能段错误，甚至遇到其他未定义行为（undefined behavior），导致程序不受控制地崩溃。

*带错误处理：*

```
int main(int argc, char *argv[]) {
    FILE *input_file;

    ...

    char *file_name = ...
    input_file = fopen(file_name, "r");
    if (input_file == NULL) {
        fprintf(stderr, "File does not exist.\n");
        return 1;
    }

    // Perform some logic using input_file.
}
```

这里我们处理了 `fopen` 失败的情况，打印一条有用的错误消息，然后返回错误码 `1`，该错误码会传播给 `main` 的调用方，从而让程序可控地退出。

<!-- 原文页面：docs/user-limits/ -->
## 用户资源上限（User limits）

!!! warning "声明"
    使用 Docker 工作区可能导致进程数上限（process limit）统计不正确，例如该字段得到负值。这是正常的。

既然你已经把 C 技能重新擦亮、也对 CS 162 的工具熟悉了一些，我们希望你能理解一个运行中的程序内部究竟有什么，以及操作系统需要处理什么。操作系统需要处理动态分配的段的大小：栈（stack）与堆（heap）。它们应当多大？动手翻一翻，弄清在 Linux 上如何获取和设置这些上限。修改 `limits.c`，让它打印最大栈大小（maximum stack size）、最大进程数（maximum number of processes）与最大文件描述符数（maximum number of file descriptors）。目前，当你编译并运行 `limits.c` 时，会看到它打印出一堆系统资源上限（栈大小、堆大小等）。不幸的是所有值都是 0。你的任务是让它打印出**真实的**上限（用软上限（soft limit），不要用硬上限（hard limit））。*提示：运行 `man getrlimit`*

你的输出应当类似这样：

```
stack size: 8000000
process limit: 10000
max file descriptors: 1000
```

上面的数值是用已废弃的 VirtualBox 虚拟机环境得到的。如果你的数值不同，不用担心，尤其是在使用其他环境时。使用虚拟机的人可能会得到 “max file descriptors” 约为 100 万的数值；这没关系。

你可以运行 `make limits` 来编译代码。运行程序请使用 `i386-exec ./limits`。

<!-- 原文页面：docs/gdb/ -->
## GDB 基础（GDB basics）

现在我们要用一个示例程序 `map` 来做一些 GDB 练习。`map` 程序的设计目的是打印出它自己的执行结构。开始之前，务必先看看构成该程序的 `map.c` 和 `recurse.c`。等你对这个程序觉得熟悉了，就可以运行 `make map` 来编译它。

!!! warning "重要"
    运行程序请使用 `i386-exec ./map`。

!!! tip "如果你好奇"
    「i386-」系列工具在本作业中是必需的，目的是确保在不同架构上得到一致的结果。「i386」是第一款 32 位 x86 CPU，也是我们将在 Pintos 项目中使用的架构。我们围绕 `qemu-i386` 安装了一些包装脚本（wrapper script），以便在你的机器上启用 x86 用户态模拟——即使你的机器是 ARM 架构的。这让你可以通过「模拟」一块虚拟 CPU，在任何架构上运行 x86 可执行文件。如果你（更）好奇这套魔法是怎么实现的，看看 [QEMU](https://www.qemu.org/docs/master/about/index.html)！

请记下你完成下面 walkthrough 每一步所用的命令。同时务必**把你在所有加粗问题上的答案记录下来并提交到 Gradescope**。我们强烈推荐用 [这个网站](http://www.unknownroad.com/rtfm/gdbtut/gdbtoc.html) 做一份易读的 GDB 复习。

!!! example "GDB walkthrough（25 步）"
    1. 用 `bash i386-gdb-map.sh` 在 `map` 可执行文件上运行 GDB。这样能确保一致的环境。**不要**直接用 `gdb map` 或 `i386-gdb map`；那会得到不同的结果。

    2. 在程序开始执行处设置断点。

    3. 让程序继续运行到该断点。

    4. **`argv` 的内存地址（十六进制）是多少？它存了什么？**

    5. 单步执行，直到第一次调用 `recur`。

    6. **`recur` 函数的内存地址是多少？**

    7. 单步跳入（step into）第一次对 `recur` 的调用。

    8. 单步执行，直到 `if` 语句。

    9. 切换到汇编视图。

    10. 逐条单步越过（step over）指令，直到 `call` 指令。

    11. **你可以用什么命令打印寄存器的值？**

    12. 单步跳入 `call` 指令。

    13. 切换回 C 代码模式。

    14. 现在打印当前的调用栈（call stack）。*提示：`backtrace` 命令是做什么的？*

    15. 现在在 `recur` 函数上设置一个只在参数为 0 时才触发的断点。

    16. 继续运行，直到命中该断点。

    17. 现在打印调用栈。

    18. **现在沿调用栈往上走，直到 `main`。`main` 函数的返回地址是多少？**（展开说，就是指向 `main` 中即将执行的下一条指令的指针。）

    19. 现在单步执行，直到 `recur` 里的 return 语句。

    20. 切换回汇编视图。

    21. **哪些指令对应 C 里的 `return 0`？**

    22. 现在切换回源码布局（source layout）。

    23. 把剩下的 3 次函数调用执行完。

    24. 让程序运行到结束。

    25. 退出 GDB。

<!-- 原文页面：docs/executable/ -->
## 从源代码到可执行文件（From source code to executable）

既然你已经看到 `map` 是如何工作的，现在我们来深入看看，我们是如何从高层的 C 代码走到可执行文件的。

本节有 10 道书面题，你必须在 Gradescope 上提交这些问题的答案。

开始之前，我们会用到几个对你来说很可能陌生的编译选项。下面是我们要用到的选项汇总。

- `-Wall` —— 打开所有编译器警告。

- `-m32` —— 按 i386 架构编译代码。

- `-E` —— 只调用预处理器（PREPROCESSOR）。

- `-S` —— 只调用编译器（COMPILER）。

- `-c` —— 只调用编译器与汇编器（ASSEMBLER）。

!!! warning "重要"
    本作业中请使用 `i386-gcc`，而不是 `gcc`。

!!! note "译者注：四个阶段的对应关系"
    原文按「预处理 → 编译 → 汇编 → 链接」四个阶段展开：`-E` 只做预处理、`-S` 只做编译（产出汇编）、`-c` 做编译加汇编（产出目标文件）、不带这些选项时还会做链接。对应关系如下（`→` 表示生成）：

    ```
    map.c      ──(-E 预处理)──→ map.i ──(-S 编译)──→ map.S ──(-c 汇编)──→ map.o ─┐
                                                                                  ├─(链接)─→ map
    recurse.c  ────────────────(-c 汇编，一步到位)──────────────→ recurse.o ─────┘
    ```

现在我们来调用编译器。编译器读取高层 C 代码，产出一类 x86 变体，即 8086 或 i386 汇编。

编译 `map.c`，运行：

```
i386-gcc -m32 -S -o map.S map.c
```

这只会对 `map.c` 调用编译器，并把汇编代码输出到 `map.S`。

**Q1.** 生成 `recurse.S`，并找出哪些指令对应 `recur(i - 1)` 的递归调用。

现在我们把编译出的代码汇编成可执行文件。要汇编代码，可以运行：

```
i386-gcc -m32 -c map.S -o map.o
```

这把我们的原始 x86 代码（`map.S`）变成机器码，即目标文件（object file，`map.o`）。

我们也可以把这两步合并，直接对 C 文件运行 `i386-gcc -m32 -c`。可以运行：

```
i386-gcc -m32 -c recurse.c -o recurse.o
```

汇编器把原始汇编代码转换成目标文件，其中包含代码以及执行所需的其他数据与元数据（metadata）。不同操作系统使用不同类型的目标文件。本课程中我们使用 ELF（Executable and Linkable Format），即 Linux 使用的目标文件格式。我们先来看看 `map.o` 和 `recurse.o`。它们是目标文件，所以我们用 `objdump` 程序来读取它们。

```
i386-objdump -D map.o
i386-objdump -D recurse.o
```

**Q2.** `.text` 与 `.data` 节（section）里分别放什么？请给出定性描述。

汇编器会生成符号表（symbol table），它是目标文件的一部分。符号表包含所有可以被另一个目标文件全局引用（即在目标文件外部引用）的符号（即全局/静态变量与函数）。

**Q3.** 我们用什么命令查看 ELF 文件里的符号？（提示：还是用 `objdump`，看 `man objdump` 找到正确的选项。）

下面是 `map.o` 符号表的一个片段：

```
00000000 g O .data 00000004 stuff
00000000 g F .text 00000060 main
...
00000000 *UND* 00000000 malloc
00000000 *UND* 00000000 recur
```

**Q4.** `g`、`O`、`F` 与 `*UND*` 这几个标记分别是什么意思？

最后，我们把两个目标文件链接起来，生成可执行文件。

```
i386-gcc -m32 map.o recurse.o -o map
```

注意我们本来也可以直接对 C 文件调用 `i386-gcc -m32 map.c recurse.c -o map`，用一条命令完成整个过程。构建系统（build system）常常把这些命令拆开，以加快编译速度（因为只有被改动的文件需要重新编译）。

**Q5.** 现在查看整个 `map` 程序的符号表。发生了什么变化？请给出总体描述，包括 `recur` 变成了什么样。

`objdump` 不只可以查看符号表——它还能向我们展示可执行文件的结构。运行 `i386-objdump -x -d map`。你会看到你的程序有几个段（segment），程序中函数与变量的名字对应着带地址或值的标签（label）。所有内容的核心就是段里的一块块数据。

在 `objdump` 的输出里，这些段位于 section 标题之下。这两个术语之间其实有细微差别，你可以在网上进一步了解。

用 `objdump` 的输出回答下面的问题：

**Q6.** `recur`（这个函数）位于哪个/哪些段或节？（`objdump` 中 `recur` 的地址不会和你在 gdb 里看到的完全一样。一个可选的进阶练习是想想为什么。*提示：见 [维基百科上关于重定位（relocation）的条目](https://en.wikipedia.org/wiki/Relocation_(computing))。*）

**Q7.** 全局变量位于哪个/哪些段或节？*提示：找找 `foo` 和 `stuff` 这两个变量。*

**Q8.** 你在任何地方看到栈（stack）段或堆（heap）段了吗？请解释。

**Q9.** 根据 `map` 的输出，栈向哪个方向增长？（***提醒：请用 `i386-exec ./map` 运行 `map`。***）

你运行 `map` 时，可能注意到它打印的是 `"CS362 is the best!"`。但我们想打印的是 `"CS162 is the best!"`。

我们来看看发生了什么，办法是调用预处理阶段。编译器读取你的 C 代码，输出新的 C 代码。这到底做了什么？是时候弄清楚了！

要预处理 `map.c`，运行：

```
i386-gcc -m32 -E -o map.i map.c
```

**Q10.** 你可以看到 gcc 生成的 `map.i` 比原始 `map.c` 文件大得多。注意 define 指令执行的是字符串替换。

**Q11.** 修改 `Makefile`，确保打印的是 `"CS162 is the best!"`。你不得修改或新增任何其他文件。提示：参考 [GCC 文档](https://gcc.gnu.org/onlinedocs/gcc/Preprocessor-Options.html) 中的这一页。

!!! note "译者注"
    原文此页的条目在渲染时多次从 1 重新开始（每段正文之后的条目都重新编号为 1），容易看乱。译文改用 Q1–Q11 连续标号：Q1–Q9 是需要提交的书面题，Q10 是一条观察，Q11 是修改 `Makefile` 的实操任务。原文开头写的是「本节有 10 道书面题」，与实际条目数略有出入；此处保留原文说法，并给出实际条目以便对照。

<!-- 原文页面：docs/submission/ -->
## 提交（Submission）

### 自动评分器（Autograder）

要把代码推送到自动评分器，执行：

```
cd ~/code/personal/hw-intro
git status
git add words/main.c words/word_count.c limits.c Makefile
git commit -m "Finished my first CS 162 assignment"
git push personal main
```

这会保存你的工作，也让授课教师有机会看到你的进展。恭喜你没有拖到最后一分钟！

到 [cs162.org/autograder](https://cs162.org/autograder) 查看关于你提交的更多细节。由于 GitHub pushhook 的一些问题，你可能需要在这个网站上手动触发一次构建。

注意，提交到 Gradescope 的书面回答不会显示在自动评分器里，也不由它批改。

希望读到这里，你对手头的工具已经稍微熟练一些了。前面的长路还需要它们！

### Gradescope

作业的书面部分要提交到 Gradescope。如果你已经选了这门课，你应该已经被加入 Gradescope 了。

如果你不在 Gradescope 或自动评分器里，请在 Ed 上发一个私密帖，并**附上你的姓名、邮箱和学号（Student ID）。**

!!! abstract "提交前检查清单"
    - [ ] `words/main.c` 与 `words/word_count.c` 已实现总词数与词频统计，`./words words.txt`、`./words words.txt words.txt`、`./words < words.txt`、`printf hi | ./words` 输出正确。
    - [ ] `limits.c` 能打印真实的栈大小、进程数上限与文件描述符数上限（用软上限）。
    - [ ] `Makefile` 已修改，使 `map` 打印 `"CS162 is the best!"`，且未改动或新增其他文件。
    - [ ] GDB 一节 25 步 walkthrough 的命令与加粗问题答案已记录。
    - [ ] 「从源代码到可执行文件」一节的书面题答案已准备提交。
    - [ ] 代码已 `git push personal main`，并在 autograder 上确认构建结果。
    - [ ] 书面答案已提交到 Gradescope。

## 原文页面索引

1. [HW 0: Introduction to CS 162](https://cs162.org/static/hw/hw-intro/) — 主页（Introduction）
2. [Setup](https://cs162.org/static/hw/hw-intro/docs/setup/) — 环境配置（Setup）
3. [Docker Workspace setup](https://cs162.org/static/hw/hw-intro/docs/setup/docker-workspace/) — Docker 工作区设置
4. [GitHub and the autograder](https://cs162.org/static/hw/hw-intro/docs/setup/github/) — GitHub 与自动评分器
5. [Workspace Configuration](https://cs162.org/static/hw/hw-intro/docs/setup/workspace-config/) — 工作区配置
6. [Editing code in your Workspace](https://cs162.org/static/hw/hw-intro/docs/setup/code/) — 在工作区中编辑代码
7. [Autograder](https://cs162.org/static/hw/hw-intro/docs/setup/autograder/) — 自动评分器
8. [Debugging git issues](https://cs162.org/static/hw/hw-intro/docs/setup/git-debug/) — 排查 git 问题
9. [Tools](https://cs162.org/static/hw/hw-intro/docs/tools/) — 工具
10. [Counting words](https://cs162.org/static/hw/hw-intro/docs/counting-words/) — 统计词频
11. [User limits](https://cs162.org/static/hw/hw-intro/docs/user-limits/) — 用户资源上限
12. [GDB basics](https://cs162.org/static/hw/hw-intro/docs/gdb/) — GDB 基础
13. [From source code to executable](https://cs162.org/static/hw/hw-intro/docs/executable/) — 从源代码到可执行文件
14. [Submission](https://cs162.org/static/hw/hw-intro/docs/submission/) — 提交
