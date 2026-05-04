from __future__ import annotations

from datetime import datetime


from .transform import extract_contract_number, normalize_date_to_yyyy_mm_dd, dataframe_to_rows
from .google_sheets import fetch_sheet_as_dataframe
from .db import get_engine, make_table, overwrite_by_date

import click
import pandas as pd


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
def cli() -> None:
    pass


@cli.command("hello")
@click.option("--name", default="world", show_default=True)
def hello_cmd(name: str) -> None:
    click.echo(f"hello, {name}!")

@cli.command("transform")
@click.option("--date", "raw_date", default="29.04.2026 14:00:00", show_default=True)
@click.option("--contract", "raw_contract", default="29389196/25 - Яндекс", show_default=True)
def transform_cmd(raw_date: str, raw_contract: str) -> None:
    source_date = normalize_date_to_yyyy_mm_dd(raw_date)
    contract_number = extract_contract_number(raw_contract)

    click.echo(f"raw_date={raw_date!r} -> source_date={source_date!r}")
    click.echo(f"raw_contract={raw_contract!r} -> contract_number={contract_number!r}")

@cli.command("fetch")
@click.option("--spreadsheet-id", required=True,)
@click.option("--sheet-name", default="Тест", show_default=True)
def fetch_cmd(spreadsheet_id: str, sheet_name: str) -> None:
    df = fetch_sheet_as_dataframe(spreadsheet_id=spreadsheet_id, sheet_name=sheet_name)

    if df.empty:
        click.echo("Пусто")
        return
    click.echo(f"columns={list(df.columns)}")
    click.echo(df.head(5).to_string(index=False))


@cli.command("load")
@click.option("--spreadsheet-id", required=True, help="ID Google sheets")
@click.option("--sheet-name", default="Тест", show_default=True, help="Имя диста в документе")
@click.option("--credentials", "credentials_path", default="credentials.json", show_default=True, help="OAuth client secret JSON")
@click.option("--token", "token_path", default="token.json", show_default=True, help="Файл токена (создается автомотически)")
@click.option("--db-url", default="sqlite:///data.db", show_default=True, help="SQLAlchemy URL. Для SQLite: sqlite:///data.db")
@click.option("--table", "table_name", default="test_task", show_default=True, help="Имя таблицы")
@click.option("--date-column", default="Дата создания заказа", show_default=True, help="название колонки с датой в таблице Google Sheets")
@click.option("--contract-column", default="Номер договора", show_default=True, help="название колонки с номером договора" )
@click.option("--overwrite-date", default="2026-03-01", show_default=True, help="Какая дата должна быть перезаписана в БД (YYYY-MM-DD)")

def load_cmd(
    spreadsheet_id: str,
    sheet_name: str,
    credentials_path: str,
    token_path: str,
    db_url: str,
    table_name: str,
    date_column: str,
    contract_column: str,
    overwrite_date: str,
) -> None:

    df = fetch_sheet_as_dataframe(
        spreadsheet_id=spreadsheet_id,
        sheet_name=sheet_name,
        credentials_path=credentials_path,
        token_path=token_path,
    )

    if df.empty:
        click.echo("Лист пуст")
        return

    if date_column not in df.columns:
        raise click.ClickException(
            f"Не найдена колонка даты '{date_column}' Доступные колонки: {list(df.columns)}"
        )

    inserted_at = datetime.now()
    all_rows = dataframe_to_rows(
        df,
        sheet_name=sheet_name,
        date_column=date_column,
        contract_column=contract_column,
        inserted_at=inserted_at,
    )

    rows_for_date = [r for r in all_rows if r.get("source_date") == overwrite_date]

    engine = get_engine(db_url)
    table= make_table(table_name)
    table.metadata.create_all(engine)

    inserted = overwrite_by_date(
        engine=engine,
        table=table,
        sheet_name=sheet_name,
        overwrite_date=overwrite_date,
        rows=rows_for_date,
    )

    click.echo(
        f"Готов. Лист='{sheet_name}', Дата={overwrite_date} , вставленно={inserted} "
    )



def main() -> None:
    cli()

if __name__ == "__main__":
    main()
