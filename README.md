# Task Tracker API (Домашнее задание)

Проект: `Ермаков_Алексей_ДЗ_ТрекерЗадач`.

## Что реализовано

- CRUD для задач.
- Список задач с фильтрацией по `status`, `topic`, `assignee_id`.
- Изменение статуса задачи (`new`, `in_progress`, `done`, `blocked`).
- Аналитика по задачам:
  - группировка по статусам;
  - группировка по теме;
  - группировка по исполнителю;
  - общий счетчик задач.
- Визуализация: PNG-график распределения задач по статусам.
- Аутентификация: JWT (`/auth/token`).
- Базовая защита от SQL-инъекций: SQLAlchemy ORM + параметризованные запросы.
- Миграции БД через Alembic.
- Автотесты на `pytest` (функциональные и негативные сценарии).
- Комментарии/докстринги в ключевых модулях (PEP 8 style).
- Docker Compose для быстрого разворачивания.

## Стек

- Python 3.12
- FastAPI
- SQLAlchemy 2
- Alembic
- PostgreSQL (в Docker Compose), SQLite (локально)
- pandas
- matplotlib + seaborn
- pytest

## Структура

- `app/` - исходный код API.
- `alembic/` - миграции.
- `tests/` - тесты.
- `docs/ERD.md` - ERD и связи.
- `docs/mini_presentation.md` - мини-презентация проекта.
- `docker-compose.yml` - контейнеры API + PostgreSQL.

## Запуск локально

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

Swagger: <http://127.0.0.1:8000/docs>

## Запуск через Docker Compose

```bash
docker compose up --build
```

После запуска:
- API: <http://127.0.0.1:8000>
- Swagger: <http://127.0.0.1:8000/docs>

Что делает контейнер API при старте:
1. Ждет готовности PostgreSQL.
2. Применяет `alembic upgrade head`.
3. Запускает `uvicorn`.

Остановить:

```bash
docker compose down
```

С удалением тома БД:

```bash
docker compose down -v
```

## Основные endpoint

- `POST /auth/register` - регистрация.
- `POST /auth/token` - получение JWT токена.
- `POST /tasks` - создать задачу.
- `GET /tasks` - список задач с фильтрами.
- `GET /tasks/{task_id}` - получить задачу.
- `PUT /tasks/{task_id}` - обновить задачу.
- `PATCH /tasks/{task_id}/status` - обновить статус задачи.
- `DELETE /tasks/{task_id}` - удалить задачу.
- `GET /analytics/summary` - аналитика по задачам.
- `GET /analytics/status-chart` - PNG-график по статусам.

## Тесты

```bash
pytest -q
```
