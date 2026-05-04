
### Что делает скрипт
- Читает лист Тест из Google Sheets по API (OAuth 2.0).
- Добавляет поле `sheet_name` (название листа).
- Из поля с договором извлекает только номер договора:
  - пример: `29389196/25 - Яндекс` → `29389196/25`
- Не сохраняет колонку `Категория`.
- Пишет строки в SQLite таблицу `test-task` с полем `inserted_at`.
- Перезаписывает в БД только данные за дату `2026-03-01`(остальные даты не трогает).

### Подготовка Google OAuth
1) В Google Cloud Console создать OAuth 2.0 Client (тип "Desktop app").
2) Скачать файл `credentials.json` в корень проекта.
3) Открыть доступ к документу Google Sheets на почту, под которой будет проходить OAuth.

 # Установка и запуск
Python >= 3.10.

Установка:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```
Запуск:

```bash
test-task load --spreadsheet-id "<YOUR_SPREADSHEET_ID>"
```

`<YOUR_SPREADSHEET_ID>` — это часть ссылки вида:
`https://docs.google.com/spreadsheets/d/<ID>/edit`

При первом запуске откроется браузер для OAuth, токен сохранится в `token.json`.

Полезные опции:
- `--date-column "Дата создания заказа"`
- `--contract-column "Номера договоров на размещение"`
- `--overwrite-date 2026-03-01`

