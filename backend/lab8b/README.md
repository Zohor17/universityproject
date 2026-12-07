# Лабораторная 8B — SQLAlchemy и миграции

Самостоятельное продолжение API из ЛР 7. Использует PostgreSQL, SQLAlchemy 2 и Alembic. Фильтрация, сортировка и пагинация выполняются запросами к БД; загрузка автора/жанров/истории выдач настроена без N+1.

## Запуск

```powershell
Set-Location backend/lab8b
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Установите DATABASE_URL только локально в .env
alembic upgrade head
uvicorn app.main:app --reload
```

Для чистой БД используйте Alembic. Затем из корня проекта загрузите тестовые жанры и читательские профили командой `psql $env:DATABASE_URL -f db/seed.sql` после задания `$env:DATABASE_URL`. Альтернативно можно применить `db/schema.sql` и `db/seed.sql`, но не запускайте DDL и Alembic на одной БД. В миграциях две ревизии: начальная схема и индексы.

## Проверка

```powershell
pytest -q
ruff check app migrations tests
```

Команды и их результаты нужно записать после запуска в окружении с Python и PostgreSQL.
