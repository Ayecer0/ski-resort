## Запуск проекта через Docker

Для запуска необходимы Docker и Docker Compose.

Сборка и запуск контейнера:

```bash
docker compose up --build -d
```

Загрузка демонстрационных данных:

```bash
docker compose exec web python manage.py loaddata demo_catalog
```

Создание администратора:

```bash
docker compose exec web python manage.py createsuperuser
```

Запуск автоматических тестов:

```bash
docker compose exec web python manage.py test -v 2
```

API доступен по адресу http://127.0.0.1:8000/api/.

Миграции выполняются автоматически при запуске контейнера.
База данных SQLite хранится в постоянном Docker Volume.

Остановка контейнера с сохранением данных:

```bash
docker compose down
```