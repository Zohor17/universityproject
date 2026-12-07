# Лабораторная 7 — REST API на FastAPI

Учебный API BookNest с CRUD для книг и авторов, фильтрами, общей пагинацией и хранением данных в памяти.

## Запуск

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Откройте `/docs` для Swagger UI, `/redoc` для ReDoc или `/health` для проверки доступности. Данные памяти сбрасываются при перезапуске сервера.

## Проверка и OpenAPI

```powershell
pytest -q
ruff check app tests
python -m app.export_openapi
```

После команды экспорта обновляется `openapi.json`. Результаты команд и скриншот Swagger UI нужно сохранить в отчёте после фактического запуска.
