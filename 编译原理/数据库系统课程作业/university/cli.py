from __future__ import annotations

import argparse
import json
from decimal import Decimal
from pathlib import Path

from .db import Database
from .seed import seed_demo_activity, seed_students_and_friends
from .service import UniversityService


def output(value) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, default=str))


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="在线大学生选课系统")
    p.add_argument("--db", default="university.duckdb", help="DuckDB 文件路径")
    p.add_argument("--backend", choices=["auto", "odbc", "duckdb"], default="auto")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("init-db")
    imp = sub.add_parser("import-courses")
    imp.add_argument("csv", nargs="?", default=str(Path(__file__).parent.parent / "course.csv"))
    seed = sub.add_parser("seed")
    seed.add_argument("--students", type=int, default=500)
    seed.add_argument("--avg-friends", type=int, default=20)
    seed.add_argument("--activity", action="store_true")
    st = sub.add_parser("add-student")
    st.add_argument("student_id"); st.add_argument("name"); st.add_argument("birth_date")
    st.add_argument("id_card"); st.add_argument("address"); st.add_argument("department_id")
    st.add_argument("--balance", type=Decimal, default=Decimal("0"))
    co = sub.add_parser("add-course")
    co.add_argument("course_id"); co.add_argument("name"); co.add_argument("department_id")
    co.add_argument("credits", type=float)
    en = sub.add_parser("enroll")
    en.add_argument("student_id"); en.add_argument("course_id")
    sc = sub.add_parser("score")
    sc.add_argument("student_id"); sc.add_argument("course_id"); sc.add_argument("score", type=float)
    fr = sub.add_parser("add-friend")
    fr.add_argument("first"); fr.add_argument("second")
    msg = sub.add_parser("message")
    msg.add_argument("sender"); msg.add_argument("receiver"); msg.add_argument("content")
    tr = sub.add_parser("transfer")
    tr.add_argument("sender"); tr.add_argument("receiver"); tr.add_argument("amount", type=Decimal)
    tr.add_argument("--remark", default="")
    login = sub.add_parser("login")
    login.add_argument("student_id")
    rec = sub.add_parser("recommend")
    rec.add_argument("--common", type=int, default=3)
    large = sub.add_parser("large-transfers")
    large.add_argument("--days", type=int, default=7)
    large.add_argument("--amount", type=float, default=1000)
    freq = sub.add_parser("frequent-transfers")
    freq.add_argument("--days", type=int, default=7)
    freq.add_argument("--times", type=int, default=3)
    return p


def main() -> None:
    args = parser().parse_args()
    with Database(args.db, args.backend) as db:
        service = UniversityService(db)
        if args.command == "init-db": service.init_schema(); output({"backend": db.actual_backend, "status": "ok"})
        elif args.command == "import-courses": output({"rows": service.import_courses(args.csv)})
        elif args.command == "seed":
            students, friendships = seed_students_and_friends(service, args.students, args.avg_friends)
            if args.activity: seed_demo_activity(service)
            output({"students": students, "friendships": friendships, "average_friends": 2 * friendships / students})
        elif args.command == "add-student": service.add_student(args.student_id, args.name, args.birth_date, args.id_card, args.address, args.department_id, args.balance); output({"status": "ok"})
        elif args.command == "add-course": service.add_course(args.course_id, args.name, args.department_id, args.credits); output({"status": "ok"})
        elif args.command == "enroll": service.enroll(args.student_id, args.course_id); output({"status": "ok"})
        elif args.command == "score": service.record_score(args.student_id, args.course_id, args.score); output({"status": "ok"})
        elif args.command == "add-friend": service.add_friend(args.first, args.second); output({"status": "ok"})
        elif args.command == "message": output({"message_id": service.send_message(args.sender, args.receiver, args.content)})
        elif args.command == "transfer": output({"transfer_id": service.transfer(args.sender, args.receiver, args.amount, args.remark)})
        elif args.command == "login": output({"login_id": service.record_login(args.student_id)})
        elif args.command == "recommend": output(service.recommend_friends(args.common))
        elif args.command == "large-transfers": output(service.large_transfer_accounts(args.days, args.amount))
        elif args.command == "frequent-transfers": output(service.frequent_transfers(args.days, args.times))


if __name__ == "__main__":
    main()

