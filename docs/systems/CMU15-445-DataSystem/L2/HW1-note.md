---
title: 从作业1中学习到内容
---

[🔗Homework1-SQL](../Homework/HW1.md)


可以使用 `.schema` 展示表具有哪些属性,对于内容比较多的表可以使用 `--indent` 来格式化输出结果

```sql
.schema athletes;
```

```bash 
CREATE TABLE athletes(code VARCHAR, "name" VARCHAR, gender BIGINT, "function" VARCHAR, country_code VARCHAR, nationality_code VARCHAR, height BIGINT, weight DOUBLE, disciplines VARCHAR, events VARCHAR, birth_date VARCHAR, occupation VARCHAR, lang VARCHAR); 
```

```sql 
.schema --indent athletes;
CREATE TABLE athletes(
  code VARCHAR,
  "name" VARCHAR,
  gender BIGINT,
  "function" VARCHAR,
  country_code VARCHAR,
  nationality_code VARCHAR,
  height BIGINT,
  weight DOUBLE,
  disciplines VARCHAR,
  events VARCHAR,
  birth_date VARCHAR,
  occupation VARCHAR,
  lang VARCHAR
);;
```

