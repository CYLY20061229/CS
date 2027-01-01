from __future__ import annotations

import random
from datetime import date, datetime, timedelta

from .service import UniversityService


SURNAMES = "赵钱孙李周吴郑王冯陈褚卫蒋沈韩杨朱秦许何吕施张孔曹严华金魏陶姜"
GIVEN = "子轩宇涵浩然欣怡梓萱雨桐俊杰思源嘉怡明哲若曦博文佳琪"
DEPARTMENTS = [
    ("CS", "计算机学院"), ("SE", "软件工程学院"),
    ("AI", "人工智能学院"), ("MA", "数学与统计学院"),
]


def seed_students_and_friends(
    service: UniversityService, count: int = 500, average_friends: int = 20,
    seed: int = 20261125,
) -> tuple[int, int]:
    if count < 2 or average_friends < 0 or average_friends >= count:
        raise ValueError("用户数或平均好友数不合法")
    if (count * average_friends) % 2:
        raise ValueError("用户数与平均好友数的乘积必须为偶数")
    rng = random.Random(seed)
    for dept_id, dept_name in DEPARTMENTS:
        service.db.execute(
            """INSERT INTO department SELECT ?, ? WHERE NOT EXISTS (
               SELECT 1 FROM department WHERE department_id = ?)""",
            (dept_id, dept_name, dept_id),
        )
    departments = [item[0] for item in DEPARTMENTS]
    for index in range(count):
        sid = f"S{index + 1:04d}"
        name = rng.choice(SURNAMES) + rng.choice(GIVEN) + rng.choice(GIVEN)
        birthday = date(2002 + index % 5, index % 12 + 1, index % 27 + 1)
        service.db.execute(
            """INSERT INTO student
               (student_id, student_name, birth_date, id_card, address,
                department_id, balance)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                sid, name, birthday, f"420100{birthday:%Y%m%d}{index:04d}",
                f"武汉市大学路{index + 1}号", departments[index % len(departments)],
                5000 + index % 1000,
            ),
        )
    # 循环图：每人连接两侧各 average_friends/2 个用户，度数恰好为目标值。
    half = average_friends // 2
    edges: set[tuple[str, str]] = set()
    for index in range(count):
        for offset in range(1, half + 1):
            a = f"S{index + 1:04d}"
            b = f"S{(index + offset) % count + 1:04d}"
            edges.add(tuple(sorted((a, b))))
    if average_friends % 2:
        for index in range(count // 2):
            a = f"S{index + 1:04d}"
            b = f"S{index + 1 + count // 2:04d}"
            edges.add((a, b))
    start = datetime.now() - timedelta(days=365)
    service.db.executemany(
        "INSERT INTO friendship VALUES (?, ?, ?)",
        ((a, b, start + timedelta(minutes=i)) for i, (a, b) in enumerate(sorted(edges))),
    )
    service.db.commit()
    return count, len(edges)


def seed_demo_activity(service: UniversityService) -> None:
    service.send_message("S0001", "S0002", "数据库课程小组讨论今晚开始。")
    service.record_login("S0001")
    # 4 次同向转账，总额超过 1000，同时覆盖两类账户查询。
    for amount in (280, 320, 350, 410):
        service.transfer("S0001", "S0002", amount, "课程资料费用")

