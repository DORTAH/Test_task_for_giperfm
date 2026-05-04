from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any

import pandas as pd

_CONTRACT_RE = re.compile(r"^\s*(\d+(?:/\d+)?)")


def extract_contract_number(value: Any) -> str | None:
    if value is None:
        return None

    s = str(value).strip()
    if not s:
        return None

    m = _CONTRACT_RE.match(s)
    if not m:
        return None

    return m.group(1)


def normalize_date_to_yyyy_mm_dd(value: Any) -> str | None:
    if value is None:
        return None

    if isinstance(value, (datetime,)):
        return value.date().isoformat()

    s = str(value).strip()
    if not s:
        return None

    formats = [
        "%Y-%m-%d",
        "%d.%m.%Y",
        "%d.%m.%Y %H:%M:%S",
        "%d.%m.%Y %H:%M",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue

    return None

def dataframe_to_rows(
    df: pd.DataFrame,
    *,
    sheet_name: str,
    date_column: str,
    contract_column: str,
    drop_category_column: str = "Категория",
    inserted_at: datetime | None = None,
) -> list[dict[str, Any]]:

    if inserted_at is None:
        inserted_at = datetime.now()

    df2 = df.copy()
    if drop_category_column in df2.columns:
        df2 = df2.drop(columns=[drop_category_column])

    rows: list[dict[str, Any]] = []
    for _, r in df2.iterrows():
        record = r.to_dict()

        contract_raw = record.get(contract_column)
        contract_number = extract_contract_number(contract_raw)

        source_date = normalize_date_to_yyyy_mm_dd(record.get(date_column))

        payload = json.dumps(record, ensure_ascii=False)
        rows.append(
            {
                "source_date": source_date,
                "sheet_name": sheet_name,
                "contract_number": contract_number,
                "contract_raw": None if contract_number is None else str(contract_raw),
                "payload": payload,
                "inserted_at": inserted_at.isoformat(timespec="seconds")
            }
        )
    return rows