# Блогикум

[![CI](https://github.com/PyStorm10x/django-sprint4/actions/workflows/ci.yml/badge.svg)](https://github.com/PyStorm10x/django-sprint4/actions/workflows/ci.yml)
[![Docker](https://github.com/PyStorm10x/django-sprint4/actions/workflows/docker.yml/badge.svg)](https://github.com/PyStorm10x/django-sprint4/actions/workflows/docker.yml)

Социальная сеть для публикации личных дневников на **Django 5.1**.

Проект реализует полноценный блог: посты с категориями, локациями и
изображениями, комментарии, реакции, теги, профили пользователей, RSS-фид,
карту сайта и административный интерфейс.

> 📚 **Вся техническая документация — в каталоге [`docs/`](docs/README.md).**
>
> Она описывает не только *что* делает код, но и *почему* он реализован
> именно так. Рекомендуется начать с
> [Обзора архитектуры](docs/architecture/overview.md) и
> [журнала архитектурных решений (ADR)](docs/adr/README.md).

## Быстрый старт

```bash
python -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate
pip install -r requirements.txt

cd blogicum
python manage.py migrate
python manage.py seed_demo        # демонстрационный контент
python manage.py runserver
```

Приложение откроется по адресу <http://127.0.0.1:8000/>.

Подробная инструкция — в [руководстве «Начало работы»](docs/guides/getting-started.md).

## Тестирование

```bash
pytest
```

Как устроены тесты — в [руководстве по тестированию](docs/guides/testing.md).

## Docker

Запуск приложения и PostgreSQL в контейнерах:

```bash
cp .env.example .env
docker compose up --build
```

Приложение — на <http://localhost:8000/>. Подробности — в
[руководстве по развёртыванию](docs/guides/deployment.md).

## CI/CD

Настроены GitHub Actions:

- **CI** — линтер (flake8) и тесты (pytest) на каждый push и pull request;
- **Docker** — сборка и публикация образа в GitHub Container Registry.

Описание конвейеров — в [руководстве по CI/CD](docs/guides/ci-cd.md).

## Структура репозитория

| Путь | Содержимое |
|---|---|
| [`blogicum/`](blogicum) | Проект Django: приложения `blog`, `pages`, `interactions`, шаблоны, статика |
| [`tests/`](tests) | Тесты на pytest |
| [`docs/`](docs/README.md) | Документация: архитектура, справочники, ADR, руководства |
| [`Dockerfile`](Dockerfile), [`docker-compose.yml`](docker-compose.yml) | Контейнеризация приложения |
| [`.github/workflows/`](.github/workflows) | CI/CD (GitHub Actions) |
| [`requirements.txt`](requirements.txt) | Зависимости |
| [`setup.cfg`](setup.cfg) | Конфигурация flake8 |
| [`pytest.ini`](pytest.ini) | Конфигурация pytest |

## Документация

| Раздел | Ссылка |
|---|---|
| Индекс документации | [docs/README.md](docs/README.md) |
| Обзор архитектуры | [docs/architecture/overview.md](docs/architecture/overview.md) |
| Структура проекта | [docs/architecture/project-structure.md](docs/architecture/project-structure.md) |
| Жизненный цикл запроса | [docs/architecture/request-lifecycle.md](docs/architecture/request-lifecycle.md) |
| Модель данных | [docs/architecture/data-model.md](docs/architecture/data-model.md) |
| Справочники (модели, представления, формы…) | [docs/reference/](docs/reference) |
| Архитектурные решения (ADR) | [docs/adr/README.md](docs/adr/README.md) |
| Руководства (старт, тесты, разработка) | [docs/guides/](docs/guides) |
| Развёртывание в Docker | [docs/guides/deployment.md](docs/guides/deployment.md) |
| CI/CD | [docs/guides/ci-cd.md](docs/guides/ci-cd.md) |

## Технологии

- **Django 5.1.1** — веб-фреймворк
- **SQLite** — база данных (учебный режим)
- **django-bootstrap5** — вёрстка и формы
- **Pillow** — обработка изображений
- **pytest + pytest-django** — тестирование
- **flake8** — линтинг

## Лицензия

См. файл [`LICENSE`](LICENSE).
