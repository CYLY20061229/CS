# Mini 语言词法分析实习

运行环境：Python 3.10 及以上版本，无第三方依赖。

```bash
python3 mini_lexer.py sample.mini
python3 mini_lexer.py sample.mini -o tokens.tsv
python3 mini_lexer.py sample.mini --json
python3 test_lexer.py
```

默认输出为 TSV，每行依次给出属性字类别、原始词素、行号和列号。关键字不区分大小写；错误信息写入标准错误，返回码为 1；文件读写错误返回 2。
