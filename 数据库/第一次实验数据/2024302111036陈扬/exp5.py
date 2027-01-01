from pathlib import Path

import duckdb


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "school.duckdb"


def export_query(connection, sql: str, filename: str) -> None:
    output_path = (BASE_DIR / filename).as_posix().replace("'", "''")
    connection.execute(
        f"COPY ({sql}) TO '{output_path}' (HEADER TRUE, DELIMITER ',')"
    )
    rows = connection.execute(sql).fetchall()
    print(f"{filename}: {len(rows)} 行")
    for row in rows:
        print(row)


def main() -> None:
    with duckdb.connect(str(DB_PATH)) as con:
        con.execute("DROP TABLE IF EXISTS teachers")
        con.execute(
            """
            CREATE TABLE teachers (
                teacher_id VARCHAR PRIMARY KEY,
                name VARCHAR NOT NULL,
                title VARCHAR NOT NULL,
                gender VARCHAR NOT NULL
            )
            """
        )
        con.executemany(
            "INSERT INTO teachers VALUES (?, ?, ?, ?)",
            [
                ("T001", "王老师", "副教授", "男"),
                ("T002", "李老师", "讲师", "女"),
                ("T003", "张老师", "教授", "男"),
                ("T004", "陈老师", "副教授", "女"),
                ("T005", "周老师", "教授", "男"),
            ],
        )

        con.execute("UPDATE teachers SET title = '副教授' WHERE name = '李老师'")
        con.execute("DELETE FROM teachers WHERE name = '王老师'")

        final_table_sql = """
            SELECT teacher_id AS 教师号,
                   name AS 姓名,
                   title AS 职称,
                   gender AS 性别
            FROM teachers
            ORDER BY teacher_id
        """
        export_query(con, final_table_sql, "exp5_teachers_final.csv")

        male_teachers_sql = """
            SELECT name AS 姓名
            FROM teachers
            WHERE gender = '男'
            ORDER BY teacher_id
        """
        export_query(con, male_teachers_sql, "exp5_male_teachers.csv")


if __name__ == "__main__":
    main()
