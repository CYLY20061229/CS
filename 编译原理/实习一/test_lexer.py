#!/usr/bin/env python3
"""Regression tests for mini_lexer.py."""

from mini_lexer import Lexer


def types(source: str) -> list[str]:
    tokens, errors = Lexer(source).scan()
    assert not errors, errors
    return [token.type for token in tokens]


def run() -> None:
    cases = [
        ("题目正例", "program ex1; begin i:=1 end.", [],
         ["program", "ID", ";", "begin", "ID", ":=", "INT", "end", ".", "EOF"]),
        ("关键字大小写", "PROGRAM P; BEGIN X:=2 END.", [],
         ["program", "ID", ";", "begin", "ID", ":=", "INT", "end", ".", "EOF"]),
        ("算术与括号", "x:=-(a+20)*3/4", [],
         ["ID", ":=", "-", "(", "ID", "+", "INT", ")", "*", "INT", "/", "INT", "EOF"]),
        ("关系运算符", "a<=b a>=b a<>b a=b a<b a>b", [],
         ["ID", "<=", "ID", "ID", ">=", "ID", "ID", "<>", "ID", "ID", "=", "ID", "ID", "<", "ID", "ID", ">", "ID", "EOF"]),
        ("逻辑关键字", "if a and not b or c then x:=1", [],
         ["if", "ID", "and", "not", "ID", "or", "ID", "then", "ID", ":=", "INT", "EOF"]),
        ("两种注释", "x:=1 {skip}\n// line\ny:=2", [],
         ["ID", ":=", "INT", "ID", ":=", "INT", "EOF"]),
    ]
    passed = 0
    for name, source, expected_errors, expected_types in cases:
        tokens, errors = Lexer(source).scan()
        actual_types = [token.type for token in tokens]
        assert actual_types == expected_types, (name, actual_types)
        assert [error.message for error in errors] == expected_errors, (name, errors)
        passed += 1

    error_cases = [
        ("非法字符", "x:=@", "无法识别的字符", 1, 4),
        ("数字开头的单词", "x:=123abc", "非法单词", 1, 4),
        ("未闭合注释", "x:=1 {missing", "注释缺少右花括号", 1, 6),
        ("中文字符", "x:=变量", "无法识别的字符", 1, 4),
    ]
    for name, source, message, line, column in error_cases:
        _, errors = Lexer(source).scan()
        assert errors, name
        assert message in errors[0].message, (name, errors[0])
        assert (errors[0].line, errors[0].column) == (line, column), (name, errors[0])
        passed += 1

    print(f"全部 {passed} 项测试通过。")


if __name__ == "__main__":
    run()
