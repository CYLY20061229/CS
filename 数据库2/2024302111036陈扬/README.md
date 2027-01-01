# 数据库系统课程实验 2

本目录包含实验报告、全部源代码和课件给出的测试用例。

## 运行环境

- Python 3.9 或更高版本
- 源代码只使用 Python 标准库

## 快速运行

在本目录执行：

```bash
python3 -m unittest discover -s tests -v
python3 candidate_keys.py < samples/candidate_a.txt
python3 normal_form.py < samples/normal_a.txt
python3 armstrong_relation.py samples/armstrong_a.txt llm_domains.json
```

`candidate_keys.py` 每行输出一个候选键。`normal_form.py` 输出 3NF 判定、违规函数依赖和 3NF 综合分解。`armstrong_relation.py` 从 JSON 域值字典读取属性取值，输出 CSV 形式的 Armstrong 关系，并自动验证关系中成立的函数依赖恰好为输入函数依赖的逻辑蕴含闭包。

提交前请把目录及压缩包名称中的“学号+姓名”替换成你的真实学号和姓名，并填写实验报告封面的对应字段。
