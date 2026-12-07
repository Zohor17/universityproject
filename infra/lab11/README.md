# Лабораторная 11 — Docker Compose и CI

Compose запускает PostgreSQL, FastAPI и Nginx с React-клиентом. Снаружи публикуется только порт `8080`; БД и API доступны только во внутренней сети Compose. API применяет Alembic перед запуском. PostgreSQL хранится в named volume.

## Запуск

```powershell
Set-Location infra/lab11
Copy-Item .env.example .env
docker compose up --build
```

Откройте `http://localhost:8080`. Остановка: `docker compose down`. Для удаления данных БД потребуется отдельно удалить volume `postgres-data`.

В `backend/lab10/Dockerfile` используется многоступенчатая сборка; runtime backend работает от непривилегированного пользователя. Frontend собирается Node-образом и обслуживается Nginx. Все сервисы имеют healthcheck/restart, web ждёт готовности API, API ждёт PostgreSQL.

## CI

Workflow `.github/workflows/labs-ci.yml` запускает Python-проверки с PostgreSQL service, клиентские unit-тесты, TypeScript/Vite build и сборку Docker-образов. Локальные проверки в этой среде не выполнялись.
