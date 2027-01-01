from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Iterable


class Database:
    """统一封装 PyODBC 与原生 DuckDB，业务层只使用标准 DB-API。"""

    def __init__(self, path: str | Path, backend: str | None = None):
        self.path = str(Path(path).expanduser().resolve())
        self.backend = (backend or os.getenv("DB_BACKEND", "auto")).lower()
        self.conn: Any = None
        self.actual_backend = ""

    def connect(self) -> "Database":
        if self.conn is not None:
            return self
        if self.backend in {"auto", "odbc"}:
            try:
                import pyodbc

                driver = os.getenv("DUCKDB_ODBC_DRIVER", "DuckDB Driver")
                self.conn = pyodbc.connect(
                    f"DRIVER={{{driver}}};DATABASE={self.path};",
                    autocommit=False,
                )
                self.actual_backend = "odbc"
                return self
            except Exception:
                if self.backend == "odbc":
                    raise
        import duckdb

        self.conn = duckdb.connect(self.path)
        self.actual_backend = "duckdb"
        return self

    def close(self) -> None:
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    def execute(self, sql: str, params: Iterable[Any] = ()):
        return self.conn.execute(sql, tuple(params))

    def executemany(self, sql: str, rows: Iterable[Iterable[Any]]):
        return self.conn.executemany(sql, [tuple(row) for row in rows])

    def query(self, sql: str, params: Iterable[Any] = ()) -> list[dict[str, Any]]:
        cursor = self.execute(sql, params)
        columns = [item[0] for item in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def scalar(self, sql: str, params: Iterable[Any] = ()) -> Any:
        row = self.execute(sql, params).fetchone()
        return None if row is None else row[0]

    def commit(self) -> None:
        self.conn.commit()

    def rollback(self) -> None:
        self.conn.rollback()

    def __enter__(self) -> "Database":
        return self.connect()

    def __exit__(self, exc_type, exc, traceback) -> None:
        if exc_type:
            self.rollback()
        else:
            self.commit()
        self.close()


def next_id(db: Database, table: str, column: str) -> int:
    allowed = {
        ("message", "message_id"),
        ("transfer", "transfer_id"),
        ("login_log", "login_id"),
    }
    if (table, column) not in allowed:
        raise ValueError("不允许的编号字段")
    return int(db.scalar(f"SELECT COALESCE(MAX({column}), 0) + 1 FROM {table}"))

