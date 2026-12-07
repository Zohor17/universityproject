# Лабораторная 10 — интеграция React и FastAPI

Frontend находится в `frontend/lab10/`, backend — в `backend/lab10/`. Клиент использует относительный `/api/v1`, а Vite проксирует `/api` на `http://localhost:8000`. В production тот же префикс обслуживает Nginx.

## Локальный запуск

1. Подготовьте PostgreSQL и примените миграции Alembic, следуя `backend/lab10/README.md`.
2. Создайте `.env` из `backend/lab10/.env.example` и задайте `DATABASE_URL` и случайный `JWT_SECRET`.
3. В первом терминале из `backend/lab10/` установите зависимости и запустите API: `py -m pip install -r requirements.txt`, затем `uvicorn app.main:app --reload`.
4. Во втором терминале из `frontend/lab10/` выполните `npm install` и `npm run dev`.
5. Создайте читателя через `/api/v1/auth/register`, войдите в клиенте и отправьте запрос на выдачу.

## Проверки

```powershell
Set-Location backend/lab10
pytest -q
ruff check app migrations tests
Set-Location ../../frontend/lab10
npm test
npm run build
```

Backend-набор содержит восемь интеграционных проверок API; клиентский набор содержит две unit-проверки парсинга ошибок и защиты от циклического refresh. Для pytest нужны мигрированная БД и переменные из `.env.example`. Сквозной запуск и проверки нужно выполнить локально и занести фактический результат в отчёт.
