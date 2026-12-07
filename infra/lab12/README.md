# Лабораторная 12 — публикация и сопровождение

Production-конфигурация находится в `docker-compose.prod.yml`. Nginx перенаправляет HTTP на HTTPS и включает TLS 1.2/1.3. PostgreSQL не публикует порт. Domain, пароль БД и JWT secret задаются только в локальном `.env.production`; его нельзя отправлять в Git. Для TLS необходим публичный VPS, DNS A/AAAA на IP сервера и входящие порты 80/443.

## Первичная публикация на Ubuntu VPS

1. Установить Docker Engine с Compose plugin. Настроить UFW для SSH, 80/tcp и 443/tcp; не открывать порт PostgreSQL.
2. Скопировать репозиторий на сервер, перейти в `infra/lab12` и создать `.env.production` из `.env.production.example`. Указать настоящий домен и email, заменить пароль БД и `JWT_SECRET` длинными случайными значениями.
3. Перед первым запуском освободить порт 80 и выпустить сертификат. Compose подставляет значения из env-файла; shell-переменные `DOMAIN`/`ACME_EMAIL` нужно экспортировать перед командой:

   ```sh
   set -a; . ./.env.production; set +a
   docker compose --env-file .env.production -f docker-compose.prod.yml --profile tools \
     run --rm --service-ports certbot certonly --standalone \
     --preferred-challenges http -d "$DOMAIN" --email "$ACME_EMAIL" \
     --agree-tos --no-eff-email
   ```

4. Собрать и поднять приложение: `docker compose --env-file .env.production -f docker-compose.prod.yml up -d --build`.
5. Проверить `https://$DOMAIN/`, HTTP-перенаправление, API через `/api/v1/...`, регистрацию и вход. Проверить TLS-сертификат в браузере.
6. Настроить расписание на сервере: `scripts/backup.sh` еженедельно и `scripts/renew-cert.sh` ежедневно/еженедельно. Renewal использует webroot ACME, после него скрипт перезагружает Nginx.

Для обновления: `git pull`, затем `docker compose --env-file .env.production -f docker-compose.prod.yml up -d --build`. Перед миграциями сохранить backup. Для восстановления выполнить `scripts/restore.sh backups/имя.sql.gz` и подтвердить замену данных словом `RESTORE`.

## Backup и recovery

`backup.sh` делает сжатый `pg_dump`, ограничивает права на папку и архив и добавляет UTC-время к имени. Копию хранить вне VPS, передавать по защищённому каналу и периодически восстанавливать на отдельной тестовой БД. `restore.sh` очищает схему `public` и загружает dump после явного подтверждения.

## Статус

Production-конфигурация и runbook подготовлены. Публичный deploy и проверка HTTPS не выполнены: для них нужны VPS, домен, DNS и доступ к серверу. Реальные секреты в репозиторий не добавлялись.
