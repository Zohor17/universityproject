# Отчёт по лабораторной работе № 11

## Docker Compose, reverse proxy и CI

**Студент:** Зорин Прохор Алексеевич<br>
**Группа:** 24-ИС-1

### Выполнено

В `infra/lab11/` создан Compose-стек `db`/`api`/`web`: PostgreSQL с named volume, FastAPI и Nginx reverse proxy для React и `/api`. Снаружи опубликован только порт 8080. Backend image собирается в два этапа и запускается от непривилегированного пользователя; миграции выполняются перед стартом API. Сервисам заданы healthcheck и restart policy. Workflow `.github/workflows/labs-ci.yml` включает backend/frontend проверки и сборку контейнеров.

### Проверка

- [x] Подготовлены compose, Dockerfiles, Nginx, CI workflow и `.env.example`.
- [ ] Выполнить `docker compose config` и `docker compose up --build`.
- [ ] Проверить healthcheck, единственный опубликованный порт и данные после перезапуска БД.
- [ ] Проверить успешный прогон GitHub Actions.

Docker локально не запускался; CI станет фактической проверкой после отправки ветки.
