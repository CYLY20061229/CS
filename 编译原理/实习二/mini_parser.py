"""Mini 语言递归下降分析器。默认读取 UTF-8 属性字 TSV 文件。"""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys

KEYWORDS = set("program begin end if then while do not and or".split())
SYMBOLS = set(":= <= >= <> = < > + - * / ( ) ; .".split())
RELATIONS = {"=", "<>", "<", "<=", ">", ">="}
SCANNER = re.compile(r"[A-Za-z][A-Za-z0-9]*|[0-9]+|:=|<=|>=|<>|[^\s]|[ \t\n\r]+|\s")


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int
    column: int

    def tsv(self):
        return f"{self.kind}\t{self.value}\t{self.line}\t{self.column}"


class AnalysisError(ValueError):
    pass


def kind_of(value):
    if value.lower() in KEYWORDS:
        return value.lower()
    if value in SYMBOLS:
        return value
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", value):
        return "ID"
    if re.fullmatch(r"[0-9]+", value):
        return "INT"
    return "INVALID"


def scan(source):
    line = column = 1
    for match in SCANNER.finditer(source):
        value = match.group()
        if not value.isspace():
            yield Token(kind_of(value), value, line, column)
        if "\n" in value:
            line += value.count("\n")
            column = len(value.rsplit("\n", 1)[-1]) + 1
        else:
            column += len(value)
    yield Token("EOF", "-", line, column)


def read_tokens(data):
    previous = (0, 0)
    found_eof = False
    for row, record in enumerate(data.splitlines(), 1):
        try:
            kind, value, line, column = record.split("\t")
            position = (int(line), int(column))
            expected_kind = "EOF" if kind == "EOF" and value == "-" else kind_of(value)
            if (found_eof or min(position) < 1 or position <= previous
                    or kind != expected_kind or not value or any(c.isspace() for c in value)):
                raise ValueError
        except ValueError:
            raise AnalysisError(f"属性字文件第 {row} 行格式错误。") from None
        yield Token(kind, value, *position)
        found_eof = kind == "EOF"
        previous = position
    if not found_eof:
        raise AnalysisError("属性字文件缺少 EOF 记录。")


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.index = 0

    @property
    def current(self):
        token = self.tokens[self.index]
        if token.kind == "INVALID":
            self.error(token, f"非法字符 {token.value!r}")
        return token

    @staticmethod
    def error(token, message):
        actual = "文件结束" if token.kind == "EOF" else repr(token.value)
        raise AnalysisError(f"第 {token.line} 行第 {token.column} 列：{message}，实际为 {actual}。")

    def accept(self, *kinds):
        if self.current.kind in kinds:
            self.index += 1
            return True
        return False

    def expect(self, kind, description=None):
        if not self.accept(kind):
            self.error(self.current, description or f"应为 {kind!r}")

    def program(self):
        self.expect("program")
        self.expect("ID", "应为程序名")
        self.expect(";")
        self.compound()
        self.expect(".")
        self.expect("EOF", "程序结束符之后有多余内容")

    def compound(self):
        self.expect("begin")
        self.statement()
        while self.accept(";"):
            self.statement()
        self.expect("end", "应为语句分隔符 ';' 或 'end'")

    def statement(self):
        if self.accept("ID"):
            self.expect(":=")
            self.expression()
        elif self.accept("if"):
            self.condition()
            self.expect("then")
            self.statement()
        elif self.accept("while"):
            self.condition()
            self.expect("do")
            self.statement()
        elif self.current.kind == "begin":
            self.compound()
        else:
            self.error(self.current, "应为赋值、if、while 或复合语句")

    def condition(self):
        self.conjunction()
        while self.accept("or"):
            self.conjunction()

    def conjunction(self):
        self.negation()
        while self.accept("and"):
            self.negation()

    def negation(self):
        while self.accept("not"):
            pass
        self.expression()
        if self.accept(*RELATIONS):
            self.expression()

    def expression(self):
        self.term()
        while self.accept("+", "-"):
            self.term()

    def term(self):
        self.factor()
        while self.accept("*", "/"):
            self.factor()

    def factor(self):
        while self.accept("+", "-"):
            pass
        if self.accept("ID", "INT"):
            return
        if self.accept("("):
            self.expression()
            self.expect(")")
        else:
            self.error(self.current, "表达式错误，应为标识符、整数或左括号")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--source", action="store_true", help="直接分析 Mini 源文件")
    modes.add_argument("--emit-tokens", action="store_true", help="将 Mini 源文件转换为属性字 TSV")
    args = cli.parse_args()
    try:
        data = args.file.read_text(encoding="utf-8-sig")
        if args.emit_tokens:
            for token in scan(data):
                print(token.tsv())
            return 0
        tokens = list(scan(data) if args.source else read_tokens(data))
        Parser(tokens).program()
    except AnalysisError as exc:
        print(exc, file=sys.stderr)
        return 1
    except RecursionError:
        print("嵌套层数超过分析器的递归上限。", file=sys.stderr)
        return 2
    except (OSError, UnicodeError) as exc:
        print(f"读取输入失败：{exc}", file=sys.stderr)
        return 2
    print("该程序是正确的。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
