# Руководство: тестирование

## Запуск тестов

Из корня проекта:

```bash
pytest
```

Запустить конкретный файл:

```bash
pytest tests/test_post.py
```

Запустить конкретный тест:

```bash
pytest tests/test_post.py::test_post
```

Показать вывод `print`/логов:

```bash
pytest -s
```

## Конфигурация

Тесты настраиваются файлом [`pytest.ini`](../../pytest.ini):

```ini
[pytest]
pythonpath = blogicum/ .
DJANGO_SETTINGS_MODULE = blogicum.settings
norecursedirs = env/*
addopts = -rE -vv --show-capture=no --disable-warnings -p no:cacheprovider
testpaths = tests/
python_files = test_*.py
django_debug_mode = true
```

| Параметр | Смысл |
|---|---|
| `pythonpath` | Добавляет `blogicum/` в путь импорта — тесты видят `blog`, `pages`, `interactions` |
| `DJANGO_SETTINGS_MODULE` | Какие настройки использовать |
| `addopts` | Подробный вывод, отключение кэша плагинов |
| `django_debug_mode` | Включает debug для pytest-django |

> Важно: несмотря на `django_debug_mode`, фикстура `enable_debug_false`
> в [`conftest.py`](../../tests/conftest.py) на каждый тест принудительно
> выставляет `DEBUG=False`, чтобы проверять собственные обработчики ошибок.

## Структура тестов

```text
tests/
├── conftest.py            # общие фикстуры и помощники
├── adapters/              # адаптеры моделей (обёртки над объектами)
├── fixtures/              # фикстуры-данные (посты, категории, …)
├── form/                  # «тестеры» форм (create/edit/delete)
├── test_post.py           # сценарии постов
├── test_comment.py        # сценарии комментариев
├── test_edit.py           # общий помощник редактирования
├── test_content.py        # контент ленты/категорий
├── test_users.py          # пользователи и профиль
├── test_emails.py         # письма (сброс пароля)
├── test_err_pages.py      # страницы ошибок
└── test_static_pages.py   # статические страницы
```

### Слои тестовой инфраструктуры

```mermaid
flowchart TB
    Tests["test_*.py"] --> Testers["form/*_tester.py"]
    Tests --> Adapters["adapters/*"]
    Testers --> Adapters
    Adapters --> Models["blog.models / interactions.models"]
    Tests --> Fixtures["fixtures/*"]
    Tests --> Conftest["conftest.py"]
```

- **Адаптеры** ([`tests/adapters/`](../../tests/adapters)) — обёртки над
  объектами моделей, дающие единый доступ к полям (`item_adapter.author` и т.п.)
  независимо от конкретных имён.
- **Фикстуры** ([`tests/fixtures/`](../../tests/fixtures)) — заготовки данных
  (посты, категории, комментарии, локации).
- **Тестеры форм** ([`tests/form/`](../../tests/form)) — переиспользуемая логика
  проверки форм создания/редактирования/удаления.

## Ключевые фикстуры (`conftest.py`)

| Фикстура | Назначение |
|---|---|
| `enable_debug_false` | `DEBUG=False` на каждый тест (autouse) |
| `user`, `another_user` | Два разных пользователя |
| `user_client`, `another_user_client` | Залогиненные клиенты |
| `unlogged_client` | Анонимный клиент |
| `PostModel`, `CommentModel` | Классы моделей (с защитой от ошибок импорта) |
| `cleanup` | Удаляет созданные тестами изображения после сессии |

## Что именно проверяется

| Файл тестов | Проверяет |
|---|---|
| [`test_post.py`](../../tests/test_post.py) | Создание/редактирование/удаление постов; видимость неопубликованных и отложенных постов для автора и чужих; 404 для несуществующих |
| [`test_comment.py`](../../tests/test_comment.py) | Комментарии и реакции |
| [`test_edit.py`](../../tests/test_edit.py) | Общий сценарий редактирования |
| [`test_content.py`](../../tests/test_content.py) | Состав ленты, категорий, пагинация |
| [`test_users.py`](../../tests/test_users.py) | Регистрация, вход, профиль |
| [`test_emails.py`](../../tests/test_emails.py) | Отправка писем сброса пароля |
| [`test_err_pages.py`](../../tests/test_err_pages.py) | Коды и шаблоны 403/404/500 |
| [`test_static_pages.py`](../../tests/test_static_pages.py) | Страницы about/rules |

## Пример: как читать сценарий доступа

В [`test_post.py`](../../tests/test_post.py) проверяется, что снятый с
публикации пост:

- **виден автору** (статус 200);
- **не виден другому пользователю** (статус 404).

Это прямо отражает логику
[`post_detail`](../../blogicum/blog/views.py), разобранную в
[Справочнике представлений](../reference/views.md).

## Написание нового теста

1. Определите сценарий (что проверяем и почему).
2. Используйте существующие фикстуры (`user_client`, `PostModel`…).
3. Помечайте БД-тесты: `@pytest.mark.django_db(transaction=True)`.
4. Понятные сообщения об ошибках — в стиле проекта (на русском, с подсказкой
   «Убедитесь, что…»).

```python
import pytest
from http import HTTPStatus

@pytest.mark.django_db(transaction=True)
def test_post_detail_visible_to_author(user_client, post):
    response = user_client.get(f'/posts/{post.id}/')
    assert response.status_code == HTTPStatus.OK, (
        'Убедитесь, что автору доступна страница его поста.'
    )
```

## Что дальше

- [Участие в разработке](contributing.md).
- [Справочник представлений](../reference/views.md) — контракты, которые
  проверяют тесты.
