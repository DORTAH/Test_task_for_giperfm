CREATE TABLE IF NOT EXISTS test_task (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_date TEXT,
    sheet_name TEXT NOT NULL,
    contract_number TEXT,
    contract_raw TEXT,
    payload TEXT NOT NULL,
    inserted_at TEXT NOT NULL
)

CREATE INDEX IF NOT EXISTS idx_test_task_source_date ON test_task(source_date);
CREATE INDEX IF NOT EXISTS idx_test_task_sheet_name ON test_task(sheet_name);