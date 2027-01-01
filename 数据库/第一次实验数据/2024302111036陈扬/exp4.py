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

        top_student_sql = """
            WITH student_avg AS (
                SELECT s.student_id,
                       s.name,
                       AVG(sc.score) AS avg_score
                FROM scores AS sc
                JOIN students AS s ON sc.student_id = s.student_id
                GROUP BY s.student_id, s.name
            )
            SELECT student_id AS 学号,
                   name AS 姓名,
                   ROUND(avg_score, 2) AS 平均分
            FROM student_avg
            WHERE avg_score = (SELECT MAX(avg_score) FROM student_avg)
            ORDER BY student_id
        """
        export_query(con, top_student_sql, "exp4_top_student.csv")

        selected_courses_sql = """
            SELECT DISTINCT s.student_id AS 学号,
                            s.name AS 姓名
            FROM students AS s
            WHERE s.student_id IN (
                SELECT sc.student_id
                FROM scores AS sc
                JOIN courses AS c ON sc.course_id = c.course_id
                WHERE c.course_name IN ('数据库优化', '高性能计算')
            )
            ORDER BY s.student_id
        """
        export_query(
            con, selected_courses_sql, "exp4_selected_course_students.csv"
        )


if __name__ == "__main__":
    main()
