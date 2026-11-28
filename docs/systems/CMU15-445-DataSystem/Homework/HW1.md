---
title: "Homework #1 · SQL"
---

# Homework #1 - SQL

最后更新：2024-09-04

!!! info "原文与说明"
    本文是 [CMU 15-445/645（Fall 2024）Homework #1](https://15445.courses.cs.cmu.edu/fall2024/homework1/) 的中文翻译，按原文顺序逐节对应。
    代码、SQL、命令、表名、列名与链接保持原样；如与英文原文有出入，以英文原文为准。
    该页面是 Fall 2024 归档版本，后续学期可能调整数据集或题目。

!!! warning "开始前请记住"
    - 这是**单人作业**，必须独立完成（不组队）。
    - 每题的答案**只允许一条 SQL 语句**；自动评分只看结果的元组集合，**输出列的顺序重要，列名不重要**。
    - 压缩提交目录时必须使用 `zip -j`，否则评分脚本无法正常工作。
    - SQLite 版本必须 **≥ 3.25**；数据集请使用课程提供的版本，而不是 Kaggle 原版。
    - 迟交政策见 [syllabus](https://15445.courses.cs.cmu.edu/fall2024/syllabus.html#late-policy)。

## 概述

第一次作业是为一个提供给你的数据集构造一组 SQL 查询。为此，你将研究 [巴黎奥运会数据](https://www.kaggle.com/datasets/piterfm/paris-2024-olympic-summer-games)。这次作业是一个机会：(1) 学习基础以及某些高级 SQL 特性；(2) 熟悉两个功能完整的 DBMS —— [SQLite](https://www.sqlite.org) 与 [DuckDB](https://duckdb.org)，它们以后可能对你有用。

这是一个单人项目，需独立完成（即不组队）。

- **发布日期：** 2024-08-28
- **截止日期：** 2024-09-08 @ 11:59pm

## 作业说明

本次作业共包含 6 道题，满分 100 分。对于每道题，你需要构造一条 SQL 查询来获取所需数据。每道题的答案应该只包含一条语句。所有题目都可以自由选择使用 SQLite 或 DuckDB 完成。完成这些题目大约需要 4–6 小时。

### 占位文件夹

创建用于提交的占位文件夹，以及每道题对应的空 SQL 文件：

```text
$ mkdir placeholder
$ cd placeholder
$ touch q1_sample.$DBMS.sql \
        q2_successful_coaches.$DBMS.sql \
        q3_Judo_athlete_medals.$DBMS.sql \
        q4_Athletics_venue_athletes.$DBMS.sql \
        q5_top5_rank_country_per_day.$DBMS.sql \
        q6_big_progress_country_female_teams.$DBMS.sql

$DBMS = duckdb or sqlite depending on which DBMS you answered that question with
```


填写好查询后，可以运行以下命令压缩文件夹：

```text
$ zip -j submission.zip placeholder/*.sql
```

`-j` 标志让你在压缩时去掉路径信息。除非你这样做，否则评分脚本将**无法**正常工作。

## 操作说明

1. 下载[数据库转储文件](https://15445.courses.cs.cmu.edu/fall2024/files/olympics-cmudb2024.db.gz)：

    ```text
    $ wget https://15445.courses.cs.cmu.edu/fall2024/files/olympics-cmudb2024.db.gz
    ```

    检查它的 MD5 校验和，确保文件下载正确：

    ```text
    $ md5sum olympics-cmudb2024.db.gz
    23836c35e58bd31c34f6b7edb26b5fe2  olympics-cmudb2024.db.gz
    ```

2. 在 shell 中运行以下命令，从提供的数据库转储中解压数据库。注意解压后的数据库文件为 **4.7MB**。

    ```text
    $ gunzip olympics-cmudb2024.db.gz
    ```

该数据集与[原始数据集](https://www.kaggle.com/datasets/piterfm/paris-2024-olympic-summer-games)略有不同，因此请**使用我们的数据集**完成本次作业。

然后按照下面的说明安装 SQLite 与 DuckDB。

### SQLite

你首先需要在开发机上安装 SQLite。

请确保使用的 SQLite 版本至少为 3.25！更旧的版本（2019 年之前）**不支持**完成本作业所需的 SQL 特性。

- **Ubuntu Linux：** 请遵循[安装说明](https://www.tutorialspoint.com/sqlite/sqlite_installation.htm)。
- **Mac OS X：** 在 Mac OS Leopard 或更高版本上，你不需要安装！它是预装的。如果确实需要，可以用 [Homebrew](https://brew.sh) 升级。

然后按照以下说明加载数据集：

1. [按照本教程](https://sqlite.org/cli.html#getting_started)检查 `sqlite3` 是否正常工作。
2. 在 SQLite 终端运行 `.tables` 命令检查数据库内容。你应该看到 **10 张表**，输出如下所示：

    ```text
    $ sqlite3 olympics-cmudb2024.db
    SQLite version 3.40.1 2022-12-28 14:03:47
    Enter ".help" for usage hints.
    sqlite> .tables
    athletes      countries     medal_info    results       tokyo_medals
    coaches       gender        medals        teams         venues
    ```

3. 运行一个简单查询，确保数据集没有损坏：

    ```text
    sqlite> select count(*) from athletes;
    11110 
    ```

### DuckDB

请遵循[安装说明](https://duckdb.org/docs/installation/?version=stable)安装命令行环境使用的 DuckDB 1.0.0 版本。

我们可以在启动 DuckDB 时直接加载数据集：

```text
$ duckdb olympics-cmudb2024.db
v1.0.0 1f98600c2c
Enter ".help" for usage hints.
D select count(*) from results;
┌──────────────┐
│ count_star() │
│    int64     │
├──────────────┤
│        21316 │
└──────────────┘ 
```

2. 你可以在 DuckDB 终端运行 `.tables` 命令检查数据库内容。你应该看到 **10 张表**。输出如下所示：

    ```text
    D .tables
    athletes      countries     medal_info    results       tokyo_medals
    coaches       gender        medals        teams         venues
    ```

### 检查 schema

下图展示了这些表的结构：![schema](https://15445.courses.cs.cmu.edu/fall2024/files/schema2024.png) **注意**：所有 `discipline` 与 `discipline_name` 字段也是相互关联的。为了保持图面清晰，这些关联没有在图中画出。

熟悉这些表的结构（它们包含哪些属性，主键和外键分别是什么）。在 `sqlite3` 终端对每张表运行 `.schema $TABLE_NAME` 命令。每张表的输出应如下面的示例所示。

#### athletes

```text
sqlite> .schema athletes
CREATE TABLE athletes(code VARCHAR, "name" VARCHAR, gender BIGINT, "function" VARCHAR, country_code VARCHAR, nationality_code VARCHAR, height BIGINT, weight DOUBLE, disciplines VARCHAR, events VARCHAR, birth_date VARCHAR, occupation VARCHAR, lang VARCHAR);
CREATE INDEX ix_athletes_code ON athletes(code);
```

包含运动员的详细信息。例如，这是表中的一行：

```text
1532872|ALEKSANYAN Artur|0|Athlete|ARM|ARM|0|0.0|['Wrestling']|["Men's Greco-Roman 97kg"]|1991-10-21|Athlete|Armenian, English, Russian
```

#### coaches

```text
sqlite> .schema coaches
CREATE TABLE coaches(code BIGINT, "name" VARCHAR, gender BIGINT, "function" VARCHAR, country_code VARCHAR, discipline VARCHAR, birth_date VARCHAR);
CREATE INDEX ix_coaches_code ON coaches(code);
```

包含教练的详细信息。例如，这是表中的一行：

```text
1533246|PEDRERO Ofelia|1|Coach|MEX|Artistic Swimming|1988-03-28
```

#### countries

```text
sqlite> .schema countries
CREATE TABLE countries(code VARCHAR, country VARCHAR, country_long VARCHAR, Population BIGINT, "GDP ($ per capita)" BIGINT, Latitude DOUBLE, Longitude DOUBLE);
CREATE INDEX ix_countries_code ON countries(code);
```

包含国家的详细信息。例如，这是表中的一行：

```text
BAR|Barbados|Barbados|279912|15700|13.193887|-59.543198
```

#### gender

```text
sqlite> .schema gender
CREATE TABLE gender(id BIGINT PRIMARY KEY, "name" VARCHAR);
```

包含性别信息。例如，这是表中的一行：

```text
0|Male
```

#### medal_info

```text
sqlite> .schema medal_info
CREATE TABLE medal_info(code BIGINT PRIMARY KEY, "name" VARCHAR);
```

包含奖牌信息。例如，这是表中的一行：

```text
1|Gold Medal
```

#### medals

```text
sqlite> .schema medals
CREATE TABLE medals(medal_code BIGINT, medal_date VARCHAR, discipline VARCHAR, "event" VARCHAR, winner_code VARCHAR);
CREATE INDEX ix_medals_code ON medals(medal_code);
CREATE INDEX ix_medals_winner_code ON medals(winner_code);
```

包含巴黎奥运会上一枚奖牌的详细信息，包括获奖者的 code 与奖牌所属的 discipline。**注意** `winner_code` 可以是运动员的 code，也可以是团队的 code。另外**注意**，每枚奖牌在这张表中只有一条记录——也就是说，对于团队，不会为每个队员各存一条记录，而是整个团队只有一条记录。例如，这是表中的一行：

```text
1|2024-07-27|Cycling Road|Men's Individual Time Trial|1903136
```

#### results

```text
sqlite> .schema results
CREATE TABLE results(date VARCHAR, event_name VARCHAR, discipline_name VARCHAR, venue VARCHAR, participant_code VARCHAR, participant_type VARCHAR, rank BIGINT, result VARCHAR, result_type VARCHAR);
```

包含巴黎奥运会每场比赛的结果。**注意** `participant_code` 可以是运动员的 code，也可以是团队的 code。另外**注意**，每个名次结果在这张表中只有一条记录——也就是说，对于团队，不会为每个队员各存一条记录，而是整个团队只有一条记录。例如，这是表中的一行：

```text
2024-08-09|Men's 10km|Marathon Swimming|Pont Alexandre III|1909030|Person|1|1:50:52.7|TIME
```

#### teams

```text
sqlite> .schema teams
CREATE TABLE teams(code VARCHAR, team VARCHAR, country_code VARCHAR, discipline VARCHAR, events VARCHAR, athletes_code VARCHAR);
CREATE INDEX ix_teams_athletes_code ON teams(athletes_code);
CREATE INDEX ix_teams_code ON teams(code);
```

包含巴黎奥运会中团队的详细信息。例如，这是表中的一行：

```text
ARCMTEAM3---CHN01|People's Republic of China|CHN|Archery|Men's Team|1913366
```

#### tokyo_medals

```text
sqlite> .schema tokyo_medals
CREATE TABLE tokyo_medals(country_code VARCHAR, gold_medal BIGINT, silver_medal BIGINT, bronze_medal BIGINT);
CREATE INDEX ix_tokyo_medals_country_code ON tokyo_medals(country_code);
```

包含参加过东京奥运会的各个国家的奖牌数。例如，这是表中的一行：

```text
USA|39|41|33
```

#### venues

```text
sqlite> .schema venues
CREATE TABLE venues(venue VARCHAR, disciplines VARCHAR, date_start VARCHAR, date_end VARCHAR);
CREATE INDEX ix_venues_code ON venues(venue);
```

包含场馆的详细信息。例如，这是表中的一行：

```text
Aquatics Centre|['Artistic Swimming', 'Diving', 'Water Polo']|2024-07-27 09:00:00|2024-08-10 20:00:00
```

### 重要澄清

请特别注意以下细节：（虽然前面已经提到过一些，但这里再次总结，以免你遗漏。）

1. `medals` 表中的 `winner_code` 与 `result` 表中的 `participant_code` 可以是运动员的 code，也可以是团队的 code。
2. 在 `medals`/`result` 表中，每枚奖牌/每个名次结果只有一条记录——也就是说，如果 `winner_code`/`participant_code` 是团队，不会为每个队员各存一条记录，而是整个团队只有一条记录。这也意味着，即使两条记录看起来完全相同，它们仍然代表不同的奖牌或名次结果。（实际上在原始数据集中，这些“相同”的记录具有不同的时间戳，为简单起见我们将其去掉了。）
3. 假设只要一个团队参加了某项比赛，该团队的**所有**成员都参加了比赛。

### 构造 SQL 查询

现在开始构造 SQL 查询，并把它们放进占位文件中。你可以先用 SQLite 开始。

#### Q1 \[0 分\]

这条查询的目的是确保你的输出格式与自动评分脚本的格式完全一致。

**文件：** q1_sample

**详情：** 按字母顺序列出所有奖牌类型。

**答案**：下面是正确的 SQL 查询和预期输出：

```text
sqlite> select distinct(name) from medal_info order by name;
Bronze Medal
Gold Medal
Silver Medal
```

你应该把这条 SQL 查询放进提交目录（placeholder）中对应的文件（q1_sample._$DBMS_.sql）。

#### Q2 \[20 分\]

找出所有**至少赢得过一枚**奖牌的成功教练。按奖牌数降序排列，奖牌数相同时按姓名字母顺序排列。

**文件：** q2_successful_coaches

**详情：** 如果一枚奖牌与某位教练拥有**相同的国家和 discipline**，则该奖牌计入该教练名下，与性别或具体项目无关。考虑用某枚奖牌的 `winner_code` 来确定其所属国家。

你的输出应如下所示：

```text
COACH_NAME|MEDAL_NUMBER
```

你的第一行应如下所示：

```text
BRECKENRIDGE Grant|9
```

#### Q3 \[20 分\]

找出 `Judo` 项目的所有运动员，并列出他们赢得的奖牌数。输出先按奖牌数降序排序，奖牌数相同时按姓名字母顺序排序。

**文件：** q3_Judo_athlete_medals

**详情：** 计入的奖牌不必来自 Judo 项目，并且一定要包含作为团队一员赢得的奖牌。如果某位运动员没有出现在 `athletes` 表中，请忽略他/她。假设只要一个团队参加了某项比赛，该团队的**所有**成员都参加了比赛。

你的输出应如下所示：

```text
ATHLETE_NAME|MEDAL_NUMBER
```

你的第一行应如下所示：

```text
ABE Hifumi|2
```

#### Q4 \[20 分\]

对于所有举办过 `Athletics` 项目比赛的场馆，列出在这些场馆参赛过的所有运动员，并按“从其国籍国到其代表国的距离”降序排序，距离相同时按姓名字母顺序排序。

**文件：** q4_Athletics_venue_athletes

**详情：** 运动员可以属于任何 discipline，并且可以在这些场馆以**团队成员或个人**身份参赛。两个国家之间的距离按它们纬度差与经度差的平方和计算。只输出具有**有效**信息的运动员（即运动员出现在 athletes 表中，且两个国家的纬度和经度都非空）。假设只要一个团队参加了某项比赛，该团队的**所有**成员都参加了比赛。

你的输出应如下所示：

```text
ATHLETE_NAME|REPRESENTED_COUNTRY_CODE|NATIONALITY_COUNTRY_CODE
```

你的第一行应如下所示：

```text
GREEN Joseph|GUM|USA
```

#### Q5 \[20 分\]

对每一天，找出当天进入前 5 名（含第 5 名）次数最多的国家。对于这些国家，还要列出它们的人口排名与 GDP 排名。输出按日期升序排序。

**文件：** q5_top5_rank_country_per_day

**提示：** 使用 `result` 表，并用 `participant_code` 找到对应的国家。如果无法从 `result` 表中的某条记录取得国家信息，请忽略该记录。

**详情：** 统计出现次数时，只考虑 `results` 表中 `rank` 不为 null 的记录。如果某一天所有 `rank` 值都为 null，则不要将该天纳入输出。如果出现次数相同，选择字母顺序在前的国家。保留日期的原始格式。另外，统计出现次数时**不要**对 `results` 表去重。（见「重要澄清」一节。）

你的输出应如下所示：

```text
DATE|COUNTRY_CODE|TOP5_APPEARANCES|GDP_RANK|POPULATION_RANK
```

你的第一行应如下所示：

```text
2024-07-25|KOR|7|38|22
```

#### Q6 \[20 分\]

列出与东京奥运会相比金牌数进步最大的五个国家。对于这五个国家中的每一个，列出其所有**全女子团队**。输出先按金牌增加数降序排序，然后按国家代码字母顺序排序，最后按团队代码字母顺序排序。

**文件：** q6_big_progress_country_female_teams

**详情：** 计算全女子团队时，如果 `teams` 表中某条记录的 `athletes_code` 在 `athletes` 表中找不到，请忽略该记录，就像它不存在一样。

**提示：** 你可能会发现 DuckDB 的 [Lateral Joins](https://duckdb.org/docs/sql/query_syntax/from.html#lateral-joins) 很有用：先找出进步最大的 5 个国家，然后用 lateral join 找出它们的全女子团队。

你的输出应如下所示：

```text
COUNTRY_CODE|INCREASED_GOLD_MEDAL_NUMBER|TEAM_CODE
```

你的第一行应如下所示：

```text
KOR|7|ARCWTEAM3---KOR01
```

## 评分标准

每次提交将根据 SQL 查询是否从数据库中取出预期的元组集合来评分。每条 SQL 查询只允许一条语句。注意，你的 SQL 查询将通过将其输出（即元组集合）与正确输出比较来进行自动评分。对于你的查询，**输出列的顺序很重要**；列名不重要。

## 迟交政策

请参阅教学大纲中的[迟交政策](https://15445.courses.cs.cmu.edu/fall2024/syllabus.html#late-policy)。

## 提交

我们使用 Gradescope 的 Autograder 评分，以便为你提供即时反馈。完成作业后，你可以把压缩文件夹 `submission.zip`（只提交一个文件）提交到 Gradescope：

- **[https://www.gradescope.com/courses/817456](https://www.gradescope.com/courses/817456)**

**重要：** 请使用 Piazza 上公布的 Gradescope 课程代码。

我们将使用类似 `diff` 的函数比较输出文件。你可以随意提交答案多次。

## 合作政策

- 每位学生必须独立完成本作业。
- 允许学生与他人讨论项目的高层细节。
- 学生**不得**在与其他学生的小组会议后复制白板内容。
- 学生**不得**复制他人的解决方案。

**警告：** 本项目的所有代码必须是你自己的。你不得复制其他学生或你在网上找到的其他来源的源代码。抄袭**不会**被容忍。更多信息请参阅 CMU 的[学术诚信政策](http://www.cmu.edu/policies/documents/Academic%20Integrity.htm)。

## 参考数据集

1. Petro. (2024). Paris 2024 Olympic Summer Games. Retrieved August 21, 2024 from [https://www.kaggle.com/datasets/piterfm/paris-2024-olympic-summer-games](https://www.kaggle.com/datasets/piterfm/paris-2024-olympic-summer-games).
2. Arjun Prasad Sarkhel. (2021). 2021 Olympics in Tokyo. Retrieved August 21, 2024 from [https://www.kaggle.com/datasets/arjunprasadsarkhel/2021-olympics-in-tokyo](https://www.kaggle.com/datasets/arjunprasadsarkhel/2021-olympics-in-tokyo).
3. Fernando Lasso. (2018). Countries of the World. Retrieved August 21, 2024 from [https://www.kaggle.com/datasets/fernandol/countries-of-the-world](https://www.kaggle.com/datasets/fernandol/countries-of-the-world).
4. bohnacker. (2022). Country Longitude Latitude. Retrieved August 21, 2024 from [https://www.kaggle.com/datasets/bohnacker/country-longitude-latitude](https://www.kaggle.com/datasets/bohnacker/country-longitude-latitude).
