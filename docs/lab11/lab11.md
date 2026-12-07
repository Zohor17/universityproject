# Отчёт по лабораторной работе № 11

## Docker Compose, reverse proxy и CI

**Студент:** Зорин Прохор Алексеевич<br>
**Группа:** 24-ИС-1

### Выполнено

В `infra/lab11/` создан Compose-стек `db`/`api`/`web`: PostgreSQL с named volume, FastAPI и Nginx reverse proxy для React и `/api`. Снаружи опубликован только порт 8080. Backend image собирается в два этапа и запускается от непривилегированного пользователя; миграции выполняются перед стартом API. Сервисам заданы healthcheck и restart policy. Workflow `.github/workflows/labs-ci.yml` включает backend/frontend проверки и сборку контейнеров.

### Проверка

- [x] Подготовлены compose, Dockerfiles, Nginx, CI workflow и `.env.example`.
- [x] GitHub Actions прошёл backend/frontend проверки и сборку API и web Docker-образов.
- [x] CI проверил конфигурации Compose для ЛР 11 и ЛР 12, поднял dev-стек и дождался healthcheck всех сервисов.
- [x] CI получил успешные ответы сайта (`/`) и API (`/api/v1/books`) через Nginx.
- [ ] На локальной машине проверить перезапуск БД с сохранением данных в named volume.

Полный стек запускался в GitHub Actions; локальный запуск и сохранение данных после перезапуска БД вручную не проверялись. [Успешный запуск GitHub Actions](https://github.com/Zohor17/universityproject/actions/runs/47820689860).
