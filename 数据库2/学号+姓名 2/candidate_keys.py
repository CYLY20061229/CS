#!/usr/bin/env python3
"""从标准输入读取关系模式与函数依赖，输出全部候选键。"""

import sys

from fd_utils import find_candidate_keys, fmt_attributes, parse_schema


def main() -> int:
    try:
        attributes, fds = parse_schema(sys.stdin)
        for key in find_candidate_keys(attributes, fds):
            print(fmt_attributes(key))
        return 0
    except ValueError as exc:
        print(f"输入错误: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
