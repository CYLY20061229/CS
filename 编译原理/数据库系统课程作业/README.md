# 在线大学生选课系统

本项目完成课程 PPT 中的全部要求：E-R 图与关系模型、课程导入、学生选课、管理员录入课程与成绩、好友、消息、转账、登录记录、好友推荐，以及大额和频繁转账查询。系统使用 Python 开发，不包含 GUI。

## 1. 环境与运行

Python 版本建议 3.10 或更高。

```bash
python3 -m pip install -r requirements.txt
python3 run.py --backend duckdb init-db
python3 run.py --backend duckdb import-courses course.csv
python3 run.py --backend duckdb seed --students 500 --avg-friends 20 --activity
```

`--backend auto` 会优先使用 PyODBC，找不到 DuckDB ODBC 驱动时自动使用原生 DuckDB。严格按课程环境通过 ODBC 连接时：

```bash
export DB_BACKEND=odbc
export DUCKDB_ODBC_DRIVER="DuckDB Driver"
python3 run.py init-db
```

Windows PowerShell 可用 `$env:DB_BACKEND="odbc"` 和 `$env:DUCKDB_ODBC_DRIVER="DuckDB Driver"` 设置变量。数据库默认保存为 `university.duckdb`。

## 2. 关系模型

- 院系（院系编号，名称）
- 学生（学号，姓名，出生日期，身份证号，地址，院系编号，余额）
- 课程（课程号，课程名称，开课院系，学分）
- 选课（学号，课程号，成绩，选课时间）
- 好友（较小学号，较大学号，成为好友时间）
- 消息（消息编号，发送者，接收者，内容，发送时间）
- 转账（转账编号，转出者，接收者，金额，转账时间，备注）
- 登录记录（登录编号，学号，登录时间）

好友表统一将较小学号放在 `student_id_low`，因此一对好友只保存一次。消息和转账在业务层检查双方必须已经是好友。转账采用事务，同时扣减转出账户、增加接收账户并保存流水，任一步失败都会回滚。

## 3. 命令接口

所有命令都支持 `--db 文件路径` 与 `--backend auto|odbc|duckdb`。以下示例省略这两个公共参数。

| 功能 | 命令与参数 |
| --- | --- |
| 建表 | `python3 run.py init-db` |
| 导入课程 | `python3 run.py import-courses [CSV路径]` |
| 生成测试数据 | `python3 run.py seed --students 500 --avg-friends 20 --activity` |
| 添加学生 | `python3 run.py add-student 学号 姓名 出生日期 身份证号 地址 院系编号 --balance 余额` |
| 管理员添加课程 | `python3 run.py add-course 课程号 课程名 院系编号 学分` |
| 学生选课 | `python3 run.py enroll 学号 课程号` |
| 管理员录入成绩 | `python3 run.py score 学号 课程号 成绩` |
| 添加好友 | `python3 run.py add-friend 学号A 学号B` |
| 发送消息 | `python3 run.py message 发送者 接收者 内容` |
| 好友转账 | `python3 run.py transfer 转出者 接收者 金额 --remark 备注` |
| 记录登录 | `python3 run.py login 学号` |
| 好友推荐 | `python3 run.py recommend --common 3` |
| 大额转账 | `python3 run.py large-transfers --days 7 --amount 1000` |
| 频繁转账 | `python3 run.py frequent-transfers --days 7 --times 3` |

`course.csv` 必须包含 `course_id,course_name,department_id,department_name,credits` 五列。导入接口可重复调用，已存在的课程不会重复写入。

## 4. 查询口径

- 好友推荐：返回恰好有 3 个共同好友、双方目前不是好友的学生对。
- 大额转账：按转出账户汇总最近 7 天的转账，返回总额达到 1000 元的账户。采用汇总口径是为了覆盖小额拆分转账。
- 频繁转账：最近 7 天内，同一转出账户向同一接收账户转账至少 3 次，返回每组最近 3 笔流水，同时给出该组总次数。

## 5. 测试

```bash
python3 -m pytest -q
```

测试使用固定随机种子生成 500 名学生和 5000 条无向好友关系，平均每人 20 个好友；随后验证课程导入、选课与成绩、消息、转账、登录、3 个共同好友推荐、大额转账及频繁转账查询。

## 6. 文件说明

- `ER图.png`：可直接提交的 E-R 图。
- `er_diagram.dot`：E-R 图可编辑源文件。
- `schema.sql`：数据库关系模式及约束。
- `course.csv`：课程导入示例。
- `university/`：数据库连接、业务服务、测试数据和命令接口。
- `tests/`：完整流程自动化测试。
- `实验报告.md`：设计、实现和验证说明。

