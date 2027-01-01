from pathlib import Path

import duckdb


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" if (BASE_DIR / "data").exists() else BASE_DIR
DB_PATH = BASE_DIR / "school.duckdb"


def load_table(connection, table: str, filename: str) -> None:
    csv_path = (DATA_DIR / filename).as_posix().replace("'", "''")
    connection.execute(
        f"CREATE OR REPLACE TABLE {table} AS "
        f"SELECT * FROM read_csv_auto('{csv_path}', header=TRUE)"
    )


def export_query(connection, sql: str, filename: str) -> None:
    output_path = (BASE_DIR / filename).as_posix().replace("'", "''")
    connection.execute(
        f"COPY ({sql}) TO '{output_path}' (HEADER TRUE, DELIMITER ',')"
    )
    rows = connection.execute(sql).fetchall()
    print(f"{filename}: {len(rows)} 行")
    for row in rows[:10]:
        print(row)


def main() -> None:
    with duckdb.connect(str(DB_PATH)) as con:
        load_table(con, "students", "students.csv")
        load_table(con, "courses", "courses.csv")
        load_table(con, "scores", "scores.csv")

        course_stats_sql = """
            SELECT c.course_id AS 课程号,
                   c.course_name AS 课程名,
                   ROUND(AVG(sc.score), 2) AS 平均分,
                   COUNT(*) AS 选课人次
            FROM scores AS sc
            JOIN courses AS c ON sc.course_id = c.course_id
            GROUP BY c.course_id, c.course_name
            ORDER BY c.course_id
        """
        export_query(con, course_stats_sql, "exp3_course_stats.csv")

        courses_above_70_sql = """
            SELECT c.course_id AS 课程号,
                   c.course_name AS 课程名,
                   ROUND(AVG(sc.score), 2) AS 平均分,
                   COUNT(*) AS 选课人次
            FROM scores AS sc
            JOIN courses AS c ON sc.course_id = c.course_id
            GROUP BY c.course_id, c.course_name
            HAVING AVG(sc.score) > 70
            ORDER BY 平均分 DESC, c.course_id
        """
        export_query(con, courses_above_70_sql, "exp3_courses_avg_gt70.csv")

        student_max_sql = """
            SELECT s.student_id AS 学号,
                   s.name AS 姓名,
                   MAX(sc.score) AS 最高成绩
            FROM scores AS sc
            JOIN students AS s ON sc.student_id = s.student_id
            GROUP BY s.student_id, s.name
            ORDER BY s.student_id
        """
        export_query(con, student_max_sql, "exp3_student_max_scores.csv")


if __name__ == "__main__":
    main()
