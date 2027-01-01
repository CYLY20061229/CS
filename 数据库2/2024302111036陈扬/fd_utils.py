"""函数依赖、闭包、候选键和最小覆盖的公共实现。"""

from __future__ import annotations

from itertools import combinations
from typing import FrozenSet, Iterable, List, Sequence, Set, Tuple

FD = Tuple[FrozenSet[str], str]


def parse_schema(lines: Iterable[str]) -> Tuple[Set[str], List[FD]]:
    cleaned = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]
    if not cleaned:
        raise ValueError("输入为空")
    attributes = {item.strip() for item in cleaned[0].split(",") if item.strip()}
    if not attributes:
        raise ValueError("属性集为空")
    fds: List[FD] = []
    for line in cleaned[1:]:
        if "->" not in line:
            raise ValueError(f"函数依赖缺少 ->：{line}")
        left_text, right_text = line.split("->", 1)
        left = frozenset(item.strip() for item in left_text.split(",") if item.strip())
        right = [item.strip() for item in right_text.split(",") if item.strip()]
        unknown = (set(left) | set(right)) - attributes
        if unknown:
            raise ValueError(f"函数依赖包含未知属性：{sorted(unknown)}")
        for attr in right:
            if attr not in left:  # 去掉平凡依赖
                fds.append((left, attr))
    return attributes, unique_fds(fds)


def unique_fds(fds: Iterable[FD]) -> List[FD]:
    return sorted(set(fds), key=lambda fd: (tuple(sorted(fd[0])), fd[1]))


def closure(seed: Iterable[str], fds: Sequence[FD]) -> Set[str]:
    result = set(seed)
    changed = True
    while changed:
        changed = False
        for left, right in fds:
            if left <= result and right not in result:
                result.add(right)
                changed = True
    return result


def find_candidate_keys(attributes: Set[str], fds: Sequence[FD]) -> List[FrozenSet[str]]:
    """按集合大小枚举，并用必含属性与超集剪枝求全部候选键。"""
    rhs = {right for _, right in fds}
    mandatory = attributes - rhs
    optional = sorted(attributes - mandatory)
    keys: List[FrozenSet[str]] = []
    for size in range(len(optional) + 1):
        for chosen in combinations(optional, size):
            candidate = frozenset(mandatory | set(chosen))
            if any(key <= candidate for key in keys):
                continue
            if closure(candidate, fds) == attributes:
                keys.append(candidate)
    return sorted(keys, key=lambda key: (len(key), tuple(sorted(key))))


def minimal_cover(fds: Sequence[FD]) -> List[FD]:
    """计算右部单属性、左部无冗余且无冗余依赖的最小覆盖。"""
    cover = unique_fds(fds)

    changed = True
    while changed:
        changed = False
        for index, (left, right) in enumerate(list(cover)):
            for attr in sorted(left):
                reduced = frozenset(set(left) - {attr})
                if right in closure(reduced, cover):
                    cover[index] = (reduced, right)
                    cover = unique_fds(cover)
                    changed = True
                    break
            if changed:
                break

    index = 0
    while index < len(cover):
        left, right = cover[index]
        others = cover[:index] + cover[index + 1 :]
        if right in closure(left, others):
            cover.pop(index)
        else:
            index += 1
    return unique_fds(cover)


def fmt_attributes(attributes: Iterable[str]) -> str:
    return ",".join(sorted(attributes))


def fmt_fd(fd: FD) -> str:
    left, right = fd
    return f"{fmt_attributes(left)}->{right}"
