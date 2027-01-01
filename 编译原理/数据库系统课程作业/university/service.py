from __future__ import annotations

import csv
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from .db import Database, next_id


class UniversityService:
    def __init__(self, db: Database):
        self.db = db

    def init_schema(self) -> None:
        schema = Path(__file__).resolve().parent.parent / "schema.sql"
        for statement in schema.read_text(encoding="utf-8").split(";"):
            if statement.strip():
                self.db.execute(statement)
        self.db.commit()

    def add_department(self, department_id: str, name: str) -> None:
        self.db.execute(
            "INSERT INTO department VALUES (?, ?)", (department_id, name)
        )
        self.db.commit()

    def add_student(
        self,
        student_id: str,
        name: str,
        birth_date: str | date,
        id_card: str,
        address: str,
        department_id: str,
        balance: float | Decimal = 0,
    ) -> None:
        self.db.execute(
            """INSERT INTO student
               (student_id, student_name, birth_date, id_card, address,
                department_id, balance)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (student_id, name, birth_date, id_card, address, department_id, balance),
        )
        self.db.commit()

    def add_course(
        self, course_id: str, name: str, department_id: str, credits: float
    ) -> None:
        self.db.execute(
            "INSERT INTO course VALUES (?, ?, ?, ?)",
            (course_id, name, department_id, credits),
        )
        self.db.commit()

    def import_courses(self, csv_path: str | Path) -> int:
        count = 0
        with Path(csv_path).open(encoding="utf-8-sig", newline="") as source:
            for row in csv.DictReader(source):
                self.db.execute(
                    """INSERT INTO department (department_id, department_name)
                       SELECT ?, ? WHERE NOT EXISTS (
                           SELECT 1 FROM department WHERE department_id = ?
                       )""",
                    (row["department_id"], row["department_name"], row["department_id"]),
                )
                self.db.execute(
                    """INSERT INTO course
                       (course_id, course_name, department_id, credits)
                       SELECT ?, ?, ?, ? WHERE NOT EXISTS (
                           SELECT 1 FROM course WHERE course_id = ?
                       )""",
                    (
                        row["course_id"], row["course_name"],
                        row["department_id"], float(row["credits"]), row["course_id"],
                    ),
                )
                count += 1
        self.db.commit()
        return count

    def enroll(self, student_id: str, course_id: str) -> None:
        self.db.execute(
            "INSERT INTO enrollment (student_id, course_id) VALUES (?, ?)",
            (student_id, course_id),
        )
        self.db.commit()

    def record_score(self, student_id: str, course_id: str, score: float) -> None:
        if not 0 <= score <= 100:
            raise ValueError("成绩必须在 0 到 100 之间")
        cursor = self.db.execute(
            "UPDATE enrollment SET score = ? WHERE student_id = ? AND course_id = ?",
            (score, student_id, course_id),
        )
        if cursor.rowcount == 0:
            raise ValueError("该学生尚未选修此课程")
        self.db.commit()

    @staticmethod
    def _friend_key(first: str, second: str) -> tuple[str, str]:
        if first == second:
            raise ValueError("不能添加自己为好友")
        return tuple(sorted((first, second)))

    def are_friends(self, first: str, second: str) -> bool:
        low, high = self._friend_key(first, second)
        return bool(
            self.db.scalar(
                """SELECT COUNT(*) FROM friendship
                   WHERE student_id_low = ? AND student_id_high = ?""",
                (low, high),
            )
        )

    def add_friend(self, first: str, second: str, since: datetime | None = None) -> None:
        low, high = self._friend_key(first, second)
        self.db.execute(
            """INSERT INTO friendship
               (student_id_low, student_id_high, friends_since)
               VALUES (?, ?, COALESCE(?, CURRENT_TIMESTAMP))""",
            (low, high, since),
        )
        self.db.commit()

    def send_message(self, sender: str, receiver: str, content: str) -> int:
        if not content.strip():
            raise ValueError("消息内容不能为空")
        if not self.are_friends(sender, receiver):
            raise ValueError("只有好友之间可以发送消息")
        message_id = next_id(self.db, "message", "message_id")
        self.db.execute(
            """INSERT INTO message
               (message_id, sender_id, receiver_id, content)
               VALUES (?, ?, ?, ?)""",
            (message_id, sender, receiver, content),
        )
        self.db.commit()
        return message_id

    def transfer(
        self, sender: str, receiver: str, amount: float | Decimal, remark: str = ""
    ) -> int:
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError("转账金额必须大于 0")
        if not self.are_friends(sender, receiver):
            raise ValueError("只有好友之间可以转账")
        balance = Decimal(str(self.db.scalar(
            "SELECT balance FROM student WHERE student_id = ?", (sender,)
        )))
        if balance < amount:
            raise ValueError("余额不足")
        transfer_id = next_id(self.db, "transfer", "transfer_id")
        try:
            self.db.execute(
                "UPDATE student SET balance = balance - ? WHERE student_id = ?",
                (amount, sender),
            )
            self.db.execute(
                "UPDATE student SET balance = balance + ? WHERE student_id = ?",
                (amount, receiver),
            )
            self.db.execute(
                """INSERT INTO transfer
                   (transfer_id, sender_id, receiver_id, amount, remark)
                   VALUES (?, ?, ?, ?, ?)""",
                (transfer_id, sender, receiver, amount, remark),
            )
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        return transfer_id

    def record_login(self, student_id: str) -> int:
        login_id = next_id(self.db, "login_log", "login_id")
        self.db.execute(
            "INSERT INTO login_log (login_id, student_id) VALUES (?, ?)",
            (login_id, student_id),
        )
        self.db.commit()
        return login_id

    def recommend_friends(self, common_count: int = 3) -> list[dict[str, Any]]:
        return self.db.query(
            """WITH edges AS (
                   SELECT student_id_low AS student_id, student_id_high AS friend_id
                   FROM friendship
                   UNION ALL
                   SELECT student_id_high, student_id_low FROM friendship
               ), candidates AS (
                   SELECT e1.student_id AS student_a,
                          e2.student_id AS student_b,
                          COUNT(*) AS common_friends
                   FROM edges e1
                   JOIN edges e2 ON e1.friend_id = e2.friend_id
                   WHERE e1.student_id < e2.student_id
                   GROUP BY e1.student_id, e2.student_id
               )
               SELECT c.student_a, a.student_name AS name_a,
                      c.student_b, b.student_name AS name_b,
                      c.common_friends
               FROM candidates c
               JOIN student a ON a.student_id = c.student_a
               JOIN student b ON b.student_id = c.student_b
               LEFT JOIN friendship f
                 ON f.student_id_low = c.student_a
                AND f.student_id_high = c.student_b
               WHERE c.common_friends = ? AND f.student_id_low IS NULL
               ORDER BY c.student_a, c.student_b""",
            (common_count,),
        )

    def large_transfer_accounts(
        self, days: int = 7, minimum_total: float = 1000
    ) -> list[dict[str, Any]]:
        return self.db.query(
            """SELECT t.sender_id, s.student_name,
                      COUNT(*) AS transfer_count,
                      SUM(t.amount) AS total_amount
               FROM transfer t
               JOIN student s ON s.student_id = t.sender_id
               WHERE t.transferred_at >= CURRENT_TIMESTAMP - (? * INTERVAL '1 day')
               GROUP BY t.sender_id, s.student_name
               HAVING SUM(t.amount) >= ?
               ORDER BY total_amount DESC""",
            (days, minimum_total),
        )

    def frequent_transfers(self, days: int = 7, times: int = 3) -> list[dict[str, Any]]:
        return self.db.query(
            """WITH recent AS (
                   SELECT *, ROW_NUMBER() OVER (
                       PARTITION BY sender_id, receiver_id
                       ORDER BY transferred_at DESC, transfer_id DESC
                   ) AS recent_no,
                   COUNT(*) OVER (
                       PARTITION BY sender_id, receiver_id
                   ) AS pair_count
                   FROM transfer
                   WHERE transferred_at >= CURRENT_TIMESTAMP - (? * INTERVAL '1 day')
               )
               SELECT sender_id, receiver_id, pair_count,
                      transfer_id, amount, transferred_at, remark
               FROM recent
               WHERE pair_count >= ? AND recent_no <= 3
               ORDER BY sender_id, receiver_id, recent_no""",
            (days, times),
        )

