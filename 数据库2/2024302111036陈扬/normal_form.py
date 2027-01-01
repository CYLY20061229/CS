#!/usr/bin/env python3
"""3NF 判定与保持依赖、无损连接的 3NF 综合分解。"""

from __future__ import annotations

import sys
from collections import defaultdict
from typing import Dict, FrozenSet, List, Sequence, Set, Tuple

from fd_utils import (
    FD,
    closure,
    find_candidate_keys,
    fmt_attributes,
    fmt_fd,
    minimal_cover,
    parse_schema,
)


def check_3nf(attributes: Set[str], fds: Sequence[FD]):
    keys = find_candidate_keys(attributes, fds)
    prime = set().union(*keys) if keys else set()
    cover = minimal_cover(fds)
    violations = []
    for left, right in cover:
        if right in left:
            continue
        left_is_superkey = closure(left, fds) == attributes
        right_is_prime = right in prime
        if not left_is_superkey and not right_is_prime:
            violations.append(((left, right), "左部不是超键，且右部属性不是素属性"))
    return not violations, violations, keys, cover


def decompose_3nf(attributes: Set[str], fds: Sequence[FD]):
    cover = minimal_cover(fds)
    grouped: Dict[FrozenSet[str], Set[str]] = defaultdict(set)
    for left, right in cover:
        grouped[left].add(right)

    relations: List[Set[str]] = [set(left) | rights for left, rights in grouped.items()]
    # 删除被其他关系包含的关系。
    relations = [
        relation
        for i, relation in enumerate(relations)
        if not any(i != j and relation < other for j, other in enumerate(relations))
    ]

    keys = find_candidate_keys(attributes, fds)
    if keys and not any(any(set(key) <= relation for relation in relations) for key in keys):
        relations.append(set(keys[0]))

    unique = []
    for relation in relations:
        if relation not in unique:
            unique.append(relation)
    unique.sort(key=lambda relation: (len(relation), tuple(sorted(relation))))

    result = []
    for relation in unique:
        local = [fd for fd in cover if set(fd[0]) | {fd[1]} <= relation]
        result.append((relation, local))
    return result


def main() -> int:
    try:
        attributes, fds = parse_schema(sys.stdin)
        is_3nf, violations, keys, cover = check_3nf(attributes, fds)
        print("判定结论: " + ("属于3NF" if is_3nf else "不属于3NF"))
        print("候选键: " + "；".join(fmt_attributes(key) for key in keys))
        if violations:
            print("违规FD:")
            for fd, reason in violations:
                print(f"  {fmt_fd(fd)}，{reason}")
        else:
            print("违规FD: 无")
        print("分解结果:")
        for index, (relation, local_fds) in enumerate(decompose_3nf(attributes, fds), 1):
            dependency_text = "；".join(fmt_fd(fd) for fd in local_fds) or "无非平凡FD"
            print(f"R{index}({fmt_attributes(relation)})   FD: {dependency_text}")
        return 0
    except ValueError as exc:
        print(f"输入错误: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
