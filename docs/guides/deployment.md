# Руководство: развёртывание в Docker

Проект упакован в контейнер: приложение запускается под **Gunicorn**, статику
отдаёт **Whitenoise**, а данные хранятся в **PostgreSQL**. Всё это описано в
[`Dockerfile`](../../Dockerfile) и [`docker-compose.yml`](../../docker-compose.yml).

## Состав инфраструктуры

```mermaid
flowchart LR
    Client[Браузер] -->|":8000"| Web["web: Gunicorn + Whitenoise"]
    Web -->|"psycopg"| DB["db: PostgreSQL 16"]
    Web -.->|"migrate + collectstatic"| Entry["entrypoint.sh"]
```

| Файл | Назначение |
|---|---|
| [`Dockerfile`](../../Dockerfile) | Образ приложения (Python 3.12 + зависимости + Gunicorn) |
| [`.dockerignore`](../../.dockerignore) | Исключает лишнее из контекста сборки |
| [`entrypoint.sh`](../../entrypoint.sh) | Миграции → сборка статики → запуск команды |
| [`docker-compose.yml`](../../docker-compose.yml) | Оркестрация `web` + `db` |
| [`.env.example`](../../.env.example) | Шаблон переменных окружения |

## Переменные окружения

[`settings.py`](../../blogicum/blogicum/settings.py) читает конфигурацию из
переменных окружения (со значениями по умолчанию для разработки):

| Переменная | Значение по умолчанию | Назначение |
|---|---|---|
| `DJANGO_SECRET_KEY` | встроенный dev-ключ | Криптоподпись (обязательно задать в проде) |
| `DJANGO_DEBUG` | `True` | Режим отладки (в проде — `False`) |
| `DJANGO_ALLOWED_HOSTS` | список dev-хостов | Разрешённые хосты через запятую |
| `SEED_DEMO` | `true` (в compose) | Наполнять базу демо-данными при старте |
| `POSTGRES_DB` | — | **Если задано — используется PostgreSQL** |
| `POSTGRES_USER` | `blogicum` | Пользователь БД |
| `POSTGRES_PASSWORD` | — | Пароль БД |
| `POSTGRES_HOST` | `db` | Хост БД |
| `POSTGRES_PORT` | `5432` | Порт БД |

> Логика выбора БД: если переменная `POSTGRES_DB` задана — PostgreSQL, иначе
> SQLite. Поэтому локальные тесты и запуск без переменных работают как раньше.

## Запуск через Docker Compose

1. Подготовьте файл окружения:

   ```bash
   cp .env.example .env
   ```

2. Соберите и запустите:

   ```bash
   docker compose up --build
   ```

3. Приложение доступно на <http://localhost:8000/>.

Что происходит при старте контейнера `web`:

1. `entrypoint.sh` применяет миграции (`migrate`).
2. Собирает статику (`collectstatic`).
3. Если `SEED_DEMO` включён — наполняет базу демо-данными (`seed_demo`).
4. Запускает Gunicorn (`blogicum.wsgi:application`).

Контейнер `web` дожидается готовности БД (`depends_on` + `healthcheck`).

### Наполнение демо-данными

По умолчанию в [`docker-compose.yml`](../../docker-compose.yml) включён флаг
`SEED_DEMO=true`, поэтому демонстрационные данные создаются автоматически при
старте контейнера `web` (сразу после миграций). Это удобно для демонстрации
проекта.

Отключить автонаполнение (например, в проде) можно так:

```bash
SEED_DEMO=false docker compose up -d
```

или задав `SEED_DEMO=false` в файле `.env`.

Наполнить базу вручную в любой момент:

```bash
docker compose exec web python manage.py seed_demo
docker compose exec web python manage.py createsuperuser
```

> Команда `seed_demo` идемпотентна: справочники создаются через
> `get_or_create`, а прежние демо-публикации предварительно удаляются.

### Остановка и очистка

```bash
docker compose down            # остановить
docker compose down -v         # остановить и удалить тома (данные!)
```

## Запуск образа без Compose

```bash
docker build -t blogicum .
docker run --rm -p 8000:8000 \
  -e DJANGO_SECRET_KEY=secret \
  -e DJANGO_DEBUG=False \
  -e DJANGO_ALLOWED_HOSTS=localhost \
  blogicum
```

Без `POSTGRES_DB` контейнер стартует на SQLite (данные не сохраняются между
запусками без тома).

## Как устроен образ

- **Базовый образ** — `python:3.12-slim` (минимальный размер).
- **Кэш слоёв** — зависимости копируются и устанавливаются отдельным слоем
  **до** копирования кода, поэтому пересборка при изменении кода быстрая.
- **Безопасность** — приложение работает под непривилегированным пользователем
  `appuser`.
- **Статика** — собирается на этапе сборки и отдаётся Whitenoise с gzip-сжатием.

## Чек-лист продакшена

- [ ] `DJANGO_DEBUG=False`
- [ ] `DJANGO_SECRET_KEY` — длинная случайная строка (не в репозитории)
- [ ] `DJANGO_ALLOWED_HOSTS` — только реальные домены
- [ ] База — PostgreSQL (задан `POSTGRES_DB`)
- [ ] За HTTPS-прокси включены `SECURE_*`-настройки
- [ ] Настроено резервное копирование тома `postgres_data`
- [ ] Медиа-файлы вынесены на постоянный том/облако

## Что читать дальше

- [CI/CD через GitHub Actions](ci-cd.md)
- [ADR-0012: Docker и CI/CD](../adr/0012-docker-ci-cd.md)
- [Справочник настроек](../reference/settings.md)
