from __future__ import annotations

from datetime import datetime
from dataclasses import dataclass
from typing import Any, Iterable

from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, delete, insert, text
from  sqlalchemy.engine import Engine

metadata = MetaData()
def make_table(table_name: str) -> Table:
    return Table(
        table_name,
        metadata,
        Column("id", Integer, primary_key=True, autoincrement=True),
        Column("source_date", String),
        Column("sheet_name", String, nullable=False),
        Column("contract_number", String),
        Column("contract_raw", String),
        Column("payload", String, nullable=False),
        Column("inserted_at", String, nullable=False)
    )

@dataclass(frozen=True)
class DbTarget:
    db_url: str
    table_name: str

def get_engine(db_url: str) -> Engine:
    return create_engine(db_url, future=True)

def ensure_schema(engine: Engine, table: Table) -> None:
    metadata.create_all(engine, tables=[table])

def overwrite_by_date(
    *,
    engine: Engine,
    table: Table,
    sheet_name: str,
    overwrite_date:str,
    rows: Iterable[dict[str, Any]],
) -> int:
    rows_list = list(rows)

    with engine.begin() as conn:
        conn.execute(
            delete(table).where(
                table.c.source_date == overwrite_date,
                table.c.sheet_name == sheet_name,
            )
        )

        if rows_list:
            conn.execute(insert(table), rows_list)


    return len(rows_list)

def run_sql_file(engine: Engine, sql_path: str) -> None:
    sql_text = open(sql_path, "r", encoding="utf-8 ").read()
    with engine.begin() as conn:
        conn.execute(text(sql_text))