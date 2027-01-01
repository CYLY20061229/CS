from pathlib import Path

import duckdb


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" if (BASE_DIR / "data").exists() else BASE_DIR
DB_PATH = BASE_DIR / "school.duckdb"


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
    students_csv = (DATA_DIR / "students.csv").as_posix().replace("'", "''")
    with duckdb.connect(str(DB_PATH)) as con:
        con.execute(
            f"""
            CREATE OR REPLACE TABLE students AS
            SELECT * FROM read_csv_auto('{students_csv}', header=TRUE)
            """
        )

        export_query(
            con,
            """
            SELECT student_id AS 学号,
                   name AS 姓名,
                   strftime(birthday, '%Y-%m') AS 出生年月
            FROM students
            ORDER BY student_id
            """,
            "exp1_students.csv",
        )

        export_query(
            con,
            """
            SELECT student_id AS 学号,
                   name AS 姓名,
                   gender AS 性别,
                   birthday AS 出生日期,
                   department AS 学院,
                   class_name AS 班级,
                   grade AS 年级
            FROM students
            WHERE gender = '女'
            ORDER BY student_id
            """,
            "exp1_females.csv",
        )


if __name__ == "__main__":
    main()
