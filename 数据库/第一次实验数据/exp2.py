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

        transcript_sql = """
            SELECT s.student_id AS 学号,
                   s.name AS 姓名,
                   c.course_name AS 课程名,
                   sc.score AS 成绩
            FROM scores AS sc
            JOIN students AS s ON sc.student_id = s.student_id
            JOIN courses AS c ON sc.course_id = c.course_id
            ORDER BY s.student_id, c.course_id, sc.semester
        """
        export_query(con, transcript_sql, "exp2_transcript.csv")

        filter_sql = """
            SELECT s.student_id AS 学号,
                   s.name AS 姓名,
                   c.course_name AS 课程名,
                   sc.score AS 成绩
            FROM scores AS sc
            JOIN students AS s ON sc.student_id = s.student_id
            JOIN courses AS c ON sc.course_id = c.course_id
            WHERE sc.score > 80
            ORDER BY sc.score DESC, s.student_id, c.course_id
        """
        export_query(con, filter_sql, "exp2_filter.csv")


if __name__ == "__main__":
    main()
