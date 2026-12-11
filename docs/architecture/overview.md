# Обзор архитектуры

## 1. Что представляет собой проект

**«Блогикум»** — это веб-приложение на **Django 5.1**, реализующее социальную
сеть для ведения личных дневников. Пользователи публикуют посты, привязывают
их к категориям и локациям, оставляют комментарии, ставят реакции «нравится»
и помечают записи тегами.

Проект намеренно построен как **учебный**: он демонстрирует широкий спектр
возможностей Django — от базовых моделей и представлений до contenttypes,
сигналов, syndication-фидов и карт сайта. При этом код следует production-подобным
практикам (слой запросов, разделение приложений, покрытие тестами).

## 2. Технологический стек

| Компонент | Версия / выбор | Роль |
|---|---|---|
| Python | 3.x | Язык |
| Django | 5.1.1 | Веб-фреймворк |
| SQLite | встроенный | База данных (учебный режим) |
| django-bootstrap5 | 24.3 | Отрисовка форм и вёрстка |
| Pillow | 11.0.0 | Обработка изображений (`ImageField`) |
| pytest + pytest-django | 8.3 / 4.9 | Тестирование |
| flake8 + плагины | 7.1 | Линтинг и docstring-контроль |

Полный список — в [`requirements.txt`](../../requirements.txt).

## 3. Архитектурный стиль

Проект следует канонической схеме Django **MVT** (Model–View–Template):
поток данных однонаправлен, каждый слой отвечает за свою задачу.

```mermaid
flowchart LR
    Client[Клиент / браузер] -->|HTTP| MW[Middleware]
    MW --> URL[URL resolver]
    URL --> View[View]
    View -->|ORM-запрос| Model[Model / ORM]
    Model -->|QuerySet| View
    View -->|context| Template[Template]
    Template -->|HTML| View
    View -->|HttpResponse| Client
```

### Слои приложения

1. **Слой моделей** — [`blogicum/blog/models.py`](../../blogicum/blog/models.py)
   и [`blogicum/interactions/models.py`](../../blogicum/interactions/models.py).
   Описывает структуру данных, связи и ограничения целостности. Бизнес-правила
   о «видимости» постов частично вынесены на уровень запросов (см. ниже).

2. **Слой запросов (query layer)** — [`blogicum/blog/utils.py`](../../blogicum/blog/utils.py).
   Централизует типовые выборки (`get_published_posts`, `annotate_and_order_posts`)
   и пагинацию (`paginate_posts`). Этот слой используют представления, теги
   шаблонов, фиды и карты сайта — единая точка правды о том, что такое
   «опубликованный пост».

3. **Слой представлений** — `views.py` в каждом приложении. Принимает решение
   о доступе, собирает данные, формирует контекст, выбирает шаблон и код ответа.

4. **Слой шаблонов** — [`blogicum/templates/`](../../blogicum/templates).
   Отвечает исключительно за отображение; логика сведена к циклам и условиям.

5. **Слой конфигурации** — [`blogicum/blogicum/settings.py`](../../blogicum/blogicum/settings.py),
   [`blogicum/blogicum/urls.py`](../../blogicum/blogicum/urls.py), контекст-процессор
   [`blogicum/blog/context_processors.py`](../../blogicum/blog/context_processors.py).

## 4. Разделение на приложения

Проект разделён на три приложения по **домену ответственности**:

| Приложение | Домен | Модели |
|---|---|---|
| `blog` | Ядро блога: контент и его жизненный цикл | `Category`, `Location`, `Post`, `Comment` |
| `pages` | Статические и ошибочные страницы | — |
| `interactions` | Взаимодействие пользователей с контентом | `Tag`, `Reaction`, `Profile` |

Обоснование такого разделения — в
[ADR-0002](../adr/0002-app-structure.md) и [ADR-0011](../adr/0011-interactions-app.md).

## 5. Сквозные механизмы (cross-cutting concerns)

| Механизм | Реализация | Где |
|---|---|---|
| Аутентификация | `django.contrib.auth`, `login_required` | [`views.py`](../../blogicum/blog/views.py), `settings.LOGIN_URL` |
| Авторизация (владение) | Явные проверки `request.user == obj.author` | [`views.py`](../../blogicum/blog/views.py) |
| Сообщения пользователю | `django.contrib.messages` + Bootstrap-алерты | [`views.py`](../../blogicum/blog/views.py), [`base.html`](../../blogicum/templates/base.html) |
| Общие данные шаблонов | Контекст-процессор `site_context` | [`context_processors.py`](../../blogicum/blog/context_processors.py) |
| Пагинация | `Paginator` в `paginate_posts` и `ListView.paginate_by` | [`utils.py`](../../blogicum/blog/utils.py), [`interactions/views.py`](../../blogicum/interactions/views.py) |
| Обработка ошибок | `handler404/403/500` | [`urls.py`](../../blogicum/blogicum/urls.py) |
| Кэширование | `LocMemCache` | [`settings.py`](../../blogicum/blogicum/settings.py) |
| Логирование | Консольный логгер `blog` | [`settings.py`](../../blogicum/blogicum/settings.py) |
| SEO | RSS-фид, `sitemap.xml` | [`feeds.py`](../../blogicum/blog/feeds.py), [`sitemaps.py`](../../blogicum/blog/sitemaps.py) |

## 6. Ключевые архитектурные принципы

1. **Единая точка правды о «публичности» контента.** Правило «пост виден,
   если он опубликован, дата наступила и категория опубликована» задано в
   [`get_published_posts()`](../../blogicum/blog/utils.py) и переиспользуется
   везде. См. [ADR-0005](../adr/0005-query-layer-utils.md).

2. **DRY через абстрактные модели.** Общие поля (`is_published`, `created_at`)
   вынесены в [`PublishedModel`](../../blogicum/blog/models.py).
   См. [ADR-0004](../adr/0004-abstract-published-model.md).

3. **Осознанный выбор FBV vs CBV.** Простые типовые сценарии — на классах;
   сценарии с нестандартными правилами доступа — на функциях.
   См. [ADR-0003](../adr/0003-fbv-vs-cbv.md).

4. **Слабая связанность приложений.** `interactions` зависит от `blog`
   (ссылается на `Post`), но `blog` ничего не знает о `interactions`.

5. **Безопасность по умолчанию.** CSRF включён, пароли валидируются,
   медиа-файлы отдаются только в режиме `DEBUG`.

## 7. Атрибуты качества

| Атрибут | Как обеспечивается |
|---|---|
| **Читаемость** | Небольшие функции, docstring-и, единый стиль (flake8, max-line-length 79). |
| **Тестируемость** | Слой запросов легко подменяется; тесты в [`tests/`](../../tests) покрывают сценарии доступа. |
| **Расширяемость** | Новый тип реакции/тег добавляется без правки ядра; новые страницы — отдельный `TemplateView`. |
| **Производительность** | `annotate(Count(...))` вместо запроса на каждый пост; `select_related` в комментариях. |
| **SEO-дружелюбность** | Фиды, карты сайта, человекочитаемые заголовки. |

## 8. Диаграмма компонентов

```mermaid
flowchart TB
    subgraph config[Конфигурация]
        S[settings.py]
        U[urls.py]
        CP[context_processors.py]
    end
    subgraph blog[Приложение blog]
        BM[models: Post/Category/Location/Comment]
        BV[views: FBV + RegistrationView]
        BU[utils: query layer]
        BT[templatetags]
        BF[feeds / sitemaps]
    end
    subgraph interactions[Приложение interactions]
        IM[models: Tag/Reaction/Profile]
        IV[views: TagListView + toggle_reaction]
        IS[signals]
    end
    subgraph pages[Приложение pages]
        PV[views: TemplateView]
    end
    U --> BV & IV & PV
    BV --> BU --> BM
    IV --> BU
    BF --> BU
    BT --> BU
    IS --> IM
    IV --> IM
```

## Что читать дальше

- Конкретные файлы и их назначение — [Структура проекта](project-structure.md).
- Как запрос проходит через систему — [Жизненный цикл запроса](request-lifecycle.md).
- Как устроены данные — [Модель данных](data-model.md).
