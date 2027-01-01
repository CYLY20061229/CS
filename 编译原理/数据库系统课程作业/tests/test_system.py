from pathlib import Path

from university.db import Database
from university.seed import seed_demo_activity, seed_students_and_friends
from university.service import UniversityService


def test_complete_workflow(tmp_path: Path):
    db_path = tmp_path / "test.duckdb"
    with Database(db_path, "duckdb") as db:
        service = UniversityService(db)
        service.init_schema()
        assert service.import_courses(Path(__file__).parents[1] / "course.csv") == 12
        students, friendships = seed_students_and_friends(service, 500, 20)
        assert students == 500
        assert friendships == 5000
        assert 2 * friendships / students == 20
        service.enroll("S0001", "CS301")
        service.record_score("S0001", "CS301", 92)
        seed_demo_activity(service)
        assert db.scalar("SELECT score FROM enrollment WHERE student_id='S0001' AND course_id='CS301'") == 92
        recommendations = service.recommend_friends(3)
        assert recommendations
        assert all(row["common_friends"] == 3 for row in recommendations)
        large = service.large_transfer_accounts()
        assert large[0]["sender_id"] == "S0001"
        assert float(large[0]["total_amount"]) == 1360
        frequent = service.frequent_transfers()
        assert len(frequent) == 3
        assert all(row["pair_count"] == 4 for row in frequent)

