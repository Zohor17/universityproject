# Лабораторная 9 — JWT и контроль доступа

Проект использует ORM и миграции из ЛР 8. Сначала поднимите PostgreSQL, создайте локальный `.env` из `.env.example`, задайте секрет не короче 32 символов и выполните `alembic upgrade head`.

```powershell
Set-Location backend/lab9
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# задайте DATABASE_URL и JWT_SECRET в локальном .env
alembic upgrade head
uvicorn app.main:app --reload
```

Регистрация `POST /api/v1/auth/register`, вход `POST /api/v1/auth/token` с form-полями `username` (email) и `password`, обновление `POST /api/v1/auth/refresh`. Для проверки роли библиотекаря используйте серверную команду, доступную только администратору БД:

```powershell
python -m scripts.promote_librarian reader@example.test
```

Не существует публичной регистрации с ролью `librarian`. Секреты из `.env` не коммитить. Refresh-токен stateless и не отзывается до истечения срока; это отмечено в `docs/security-review.md`.
