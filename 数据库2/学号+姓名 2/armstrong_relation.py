#!/usr/bin/env python3
"""利用 JSON 域值构造并验证 Armstrong 关系。"""

from __future__ import annotations

import csv
import json
import sys
from itertools import combinations
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Set

from fd_utils import FD, closure, parse_schema


def powerset(attributes: Sequence[str]):
    for size in range(len(attributes) + 1):
        for group in combinations(attributes, size):
            yield frozenset(group)


def closed_sets(attributes: Set[str], fds: Sequence[FD]):
    """返回 F 下全部不同闭集；每个闭集对应一个二元组反例块。"""
    result = {frozenset(closure(group, fds)) for group in powerset(sorted(attributes))}
    return sorted(result, key=lambda item: (len(item), tuple(sorted(item))))


def load_domains(path: Path, attributes: Set[str]) -> Dict[str, List[str]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("域值 JSON 的顶层必须是对象")
    domains: Dict[str, List[str]] = {}
    for attr in attributes:
        values = data.get(attr)
        if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
            raise ValueError(f"属性 {attr} 缺少字符串数组形式的域值")
        if len(values) != len(set(values)):
            raise ValueError(f"属性 {attr} 的域值存在重复")
        domains[attr] = values
    return domains


def construct_armstrong(attributes: Set[str], fds: Sequence[FD], domains: Dict[str, List[str]]):
    attrs = sorted(attributes)
    empty_closure = closure(set(), fds)
    blocks = [closed for closed in closed_sets(attributes, fds) if closed != attributes]
    cursors = {attr: 0 for attr in attrs}
    global_values = {}
    for attr in empty_closure:
        global_values[attr] = domains[attr][0]
        cursors[attr] = 1

    def take(attr: str) -> str:
        pos = cursors[attr]
        if pos >= len(domains[attr]):
            raise ValueError(f"属性 {attr} 的域值不足，至少还需要更多不同取值")
        cursors[attr] += 1
        return domains[attr][pos]

    rows = []
    for closed in blocks:
        first, second = {}, {}
        for attr in attrs:
            if attr in empty_closure:
                first[attr] = second[attr] = global_values[attr]
            elif attr in closed:
                value = take(attr)
                first[attr] = second[attr] = value
            else:
                first[attr] = take(attr)
                second[attr] = take(attr)
        rows.extend([first, second])
    # 若 F 蕴含所有函数依赖，则一个元组即可作为 Armstrong 关系。
    if not rows:
        rows.append(
            {attr: global_values[attr] if attr in global_values else take(attr) for attr in attrs}
        )
    return rows


def relation_satisfies(rows, left: Iterable[str], right: str) -> bool:
    left = tuple(left)
    seen = {}
    for row in rows:
        determinant = tuple(row[attr] for attr in left)
        if determinant in seen and seen[determinant] != row[right]:
            return False
        seen[determinant] = row[right]
    return True


def validate_exact(attributes: Set[str], fds: Sequence[FD], rows) -> None:
    attrs = sorted(attributes)
    for left in powerset(attrs):
        implied = closure(left, fds)
        for right in attrs:
            expected = right in implied
            actual = relation_satisfies(rows, left, right)
            if expected != actual:
                raise AssertionError(
                    f"验证失败: {','.join(sorted(left))}->{right}，期望 {expected}，实际 {actual}"
                )


def main(argv: Sequence[str]) -> int:
    if len(argv) != 3:
        print("用法: python3 armstrong_relation.py <模式文件> <域值JSON>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as handle:
            attributes, fds = parse_schema(handle)
        domains = load_domains(Path(argv[2]), attributes)
        rows = construct_armstrong(attributes, fds, domains)
        validate_exact(attributes, fds, rows)
        writer = csv.DictWriter(sys.stdout, fieldnames=sorted(attributes))
        writer.writeheader()
        writer.writerows(rows)
        print(f"# 验证通过：{len(rows)} 个元组，成立的全部 FD 恰好为 F+", file=sys.stderr)
        return 0
    except (OSError, ValueError, json.JSONDecodeError, AssertionError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
