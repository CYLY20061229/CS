#!/usr/bin/env python3
"""Mini language lexical analyzer.

The default output is a four-column TSV stream:
TOKEN_TYPE <tab> LEXEME <tab> LINE <tab> COLUMN
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


KEYWORDS = {
    "program",
    "begin",
    "end",
    "if",
    "then",
    "while",
    "do",
    "and",
    "or",
    "not",
}

TWO_CHAR_TOKENS = {":=", "<=", ">=", "<>"}
ONE_CHAR_TOKENS = {"+", "-", "*", "/", "=", "<", ">", ";", ",", ".", "(", ")"}


@dataclass(frozen=True)
class Token:
    type: str
    lexeme: str
    line: int
    column: int


@dataclass(frozen=True)
class LexicalError:
    message: str
    lexeme: str
    line: int
    column: int

    def __str__(self) -> str:
        return f"第 {self.line} 行第 {self.column} 列：{self.message}（{self.lexeme!r}）。"


class Lexer:
    def __init__(self, source: str) -> None:
        self.source = source
        self.index = 0
        self.line = 1
        self.column = 1
        self.tokens: list[Token] = []
        self.errors: list[LexicalError] = []

    def current(self) -> str:
        return self.source[self.index] if self.index < len(self.source) else ""

    def peek(self, distance: int = 1) -> str:
        position = self.index + distance
        return self.source[position] if position < len(self.source) else ""

    def advance(self) -> str:
        character = self.current()
        if not character:
            return ""
        self.index += 1
        if character == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return character

    def emit(self, token_type: str, lexeme: str, line: int, column: int) -> None:
        self.tokens.append(Token(token_type, lexeme, line, column))

    def scan(self) -> tuple[list[Token], list[LexicalError]]:
        while self.current():
            character = self.current()
            if character.isspace():
                self.advance()
                continue

            start_line, start_column = self.line, self.column

            if character == "{" :
                self.scan_brace_comment(start_line, start_column)
            elif character == "/" and self.peek() == "/":
                self.scan_line_comment()
            elif character.isascii() and character.isalpha():
                self.scan_identifier(start_line, start_column)
            elif character.isascii() and character.isdigit():
                self.scan_integer(start_line, start_column)
            elif character + self.peek() in TWO_CHAR_TOKENS:
                lexeme = self.advance() + self.advance()
                self.emit(lexeme, lexeme, start_line, start_column)
            elif character in ONE_CHAR_TOKENS:
                self.advance()
                self.emit(character, character, start_line, start_column)
            else:
                self.advance()
                self.errors.append(
                    LexicalError("无法识别的字符", character, start_line, start_column)
                )

        self.emit("EOF", "-", self.line, self.column)
        return self.tokens, self.errors

    def scan_identifier(self, line: int, column: int) -> None:
        start = self.index
        while self.current().isascii() and self.current().isalnum():
            self.advance()
        lexeme = self.source[start:self.index]
        normalized = lexeme.lower()
        token_type = normalized if normalized in KEYWORDS else "ID"
        self.emit(token_type, lexeme, line, column)

    def scan_integer(self, line: int, column: int) -> None:
        start = self.index
        while self.current().isascii() and self.current().isdigit():
            self.advance()
        if self.current().isascii() and self.current().isalpha():
            while self.current().isascii() and self.current().isalnum():
                self.advance()
            lexeme = self.source[start:self.index]
            self.errors.append(
                LexicalError("非法单词：标识符不能以数字开头", lexeme, line, column)
            )
            return
        lexeme = self.source[start:self.index]
        self.emit("INT", lexeme, line, column)

    def scan_line_comment(self) -> None:
        self.advance()
        self.advance()
        while self.current() and self.current() != "\n":
            self.advance()

    def scan_brace_comment(self, line: int, column: int) -> None:
        start = self.index
        self.advance()
        while self.current() and self.current() != "}":
            self.advance()
        if not self.current():
            self.errors.append(
                LexicalError("注释缺少右花括号", self.source[start:self.index], line, column)
            )
            return
        self.advance()


def escape_tsv(value: str) -> str:
    return value.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n")


def format_tsv(tokens: list[Token]) -> str:
    return "\n".join(
        f"{token.type}\t{escape_tsv(token.lexeme)}\t{token.line}\t{token.column}"
        for token in tokens
    ) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mini 语言词法分析器")
    parser.add_argument("source", type=Path, help="UTF-8 编码的 Mini 源程序")
    parser.add_argument("-o", "--output", type=Path, help="输出文件；默认写入标准输出")
    parser.add_argument("--json", action="store_true", help="输出 JSON，而不是 TSV")
    args = parser.parse_args(argv)

    try:
        source = args.source.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"无法读取源文件：{error}", file=sys.stderr)
        return 2

    tokens, errors = Lexer(source).scan()
    output = (
        json.dumps([asdict(token) for token in tokens], ensure_ascii=False, indent=2) + "\n"
        if args.json
        else format_tsv(tokens)
    )

    try:
        if args.output:
            args.output.write_text(output, encoding="utf-8")
        else:
            sys.stdout.write(output)
    except OSError as error:
        print(f"无法写入输出：{error}", file=sys.stderr)
        return 2

    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
