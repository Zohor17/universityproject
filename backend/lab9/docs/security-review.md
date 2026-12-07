# Security review — BookNest Lab 9

Проверка исходного кода по 15 пунктам. Отмеченные ниже настройки подготовлены в репозитории; runtime-проверка ещё не выполнялась.

| № | Проверка | Реализация |
|---|---|---|
| 1 | Секрет JWT хранится вне кода | `app/config.py`, `.env.example` содержит только демонстрационное значение |
| 2 | Для токенов разрешён только HS256 | `app/core/security.py: ALGORITHM` и `jwt.decode(... algorithms=[ALGORITHM])` |
| 3 | У access-токена короткий срок жизни | `app/core/security.py: ACCESS_TTL` — 20 минут |
| 4 | Refresh-токен ограничен 7 днями | `app/core/security.py: REFRESH_TTL` |
| 5 | Различаются access и refresh | claim `type`, проверка `decode_token` |
| 6 | JWT содержит `sub`, `role`, `exp`, `iat`, `type` | `app/core/security.py: create_token` |
| 7 | Пароли хешируются bcrypt | `app/core/security.py: CryptContext` |
| 8 | Пароли не возвращаются в API | `app/schemas/auth.py: UserRead` |
| 9 | Регистрация ограничивает формат и длину пароля | `app/schemas/auth.py: RegisterRequest` |
| 10 | Дублирующий email не создаёт учётную запись | `app/routers/auth.py: register`, ответ 409 |
| 11 | Закрытые учётные записи не получают токен | `app/routers/auth.py: issue_token` |
| 12 | Идентичность берётся из проверенного JWT | `app/core/auth.py: get_current_user` |
| 13 | Изменение каталога ограничено библиотекарем | `app/routers/books.py`, `app/routers/authors.py` используют `LibrarianUser` |
| 14 | Профиль и выдача проверяют владельца | `app/routers/profiles.py`, `app/routers/loans.py` |
| 15 | CORS ограничен списком origin, методов и заголовков | `app/main.py`, конфигурация `CORS_ORIGINS` |

## Ограничения

Refresh-токены stateless и не отзываются до истечения срока; для production нужна таблица сессий или denylist. Перед публикацией заменить `JWT_SECRET`, задавать HTTPS и настроить rate limit на регистрации/входе.
