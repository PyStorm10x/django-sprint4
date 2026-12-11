# Руководство: CI/CD через GitHub Actions

Непрерывная интеграция и доставка настроены в каталоге
[`.github/workflows/`](../../.github/workflows). Каждый push и pull request
автоматически проверяется, а собранный Docker-образ публикуется в реестр.

## Обзор конвейеров

```mermaid
flowchart LR
    Push[push / pull_request] --> CI[CI: lint + test]
    Push --> Docker[Docker: build & push]
    CI --> Green{Зелёный?}
    Green -- да --> Merge[Можно мёржить]
    Docker --> GHCR[(ghcr.io/OWNER/REPO)]
```

| Workflow | Файл | Когда запускается |
|---|---|---|
| **CI** | [`ci.yml`](../../.github/workflows/ci.yml) | Push в `main`/`master`, любой PR |
| **Docker** | [`docker.yml`](../../.github/workflows/docker.yml) | Push в `main`/`master`, теги `v*`, PR с изменениями Docker-файлов |

---

## CI — `.github/workflows/ci.yml`

Два независимых задания, выполняются параллельно:

### `lint` — проверка стиля

1. Checkout, установка Python 3.12 (с кэшем `pip`).
2. Установка зависимостей из [`requirements.txt`](../../requirements.txt).
3. `flake8 blogicum` — проверка стиля по правилам
   [`setup.cfg`](../../setup.cfg).

### `test` — запуск тестов

1. Checkout, установка Python и зависимостей.
2. `pytest` с покрытием:

   ```bash
   pytest --cov=blog --cov=pages --cov=interactions \
          --cov-report=term-missing --cov-report=xml
   ```

3. Отчёт `coverage.xml` загружается как артефакт (`actions/upload-artifact`).

**Почему параллельно:** линтер и тесты независимы — это ускоряет обратную связь.

**Почему `concurrency` с `cancel-in-progress`:** новый push отменяет устаревший
прогон той же ветки, экономя минуты CI.

---

## Docker — `.github/workflows/docker.yml`

Собирает образ и публикует его в **GitHub Container Registry (GHCR)**.

| Шаг | Что делает |
|---|---|
| `docker/setup-buildx-action` | Включает современный сборщик BuildKit |
| `docker/login-action` | Вход в `ghcr.io` под `GITHUB_TOKEN` (только не для PR) |
| `docker/metadata-action` | Генерирует теги: ветка, git-тег, короткий SHA, `latest` |
| `docker/build-push-action` | Собирает и (вне PR) публикует образ |

**Тегирование** (через `docker/metadata-action`):

- `type=ref,event=branch` — имя ветки;
- `type=ref,event=tag` — git-тег (например, `v1.0.0`);
- `type=sha,format=short` — короткий хеш коммита;
- `type=raw,value=latest,enable={{is_default_branch}}` — `latest` только с
  основной ветки.

**Кэширование слоёв:** `cache-from: type=gha` / `cache-to: type=gha,mode=max` —
сборка переиспользует слои между прогонами.

**Безопасность:** на pull request образ собирается, но **не** публикуется
(`push: ${{ github.event_name != 'pull_request' }}`).

---

## Использование опубликованного образа

После первого успешного прогона образ доступен по адресу:

```text
ghcr.io/<owner>/<repo>:latest
```

Запуск:

```bash
docker pull ghcr.io/<owner>/<repo>:latest
docker run --rm -p 8000:8000 \
  -e DJANGO_SECRET_KEY=secret \
  -e DJANGO_DEBUG=False \
  -e DJANGO_ALLOWED_HOSTS=localhost \
  ghcr.io/<owner>/<repo>:latest
```

## Как воспроизвести проверки локально

Перед коммитом полезно повторить то, что делает CI:

```bash
# Линтер
flake8 blogicum

# Тесты с покрытием
pytest --cov=blog --cov=pages --cov=interactions --cov-report=term-missing
```

## Возможные доработки

- Публикация пакета/артефактов релиза.
- Матрица версий Python (3.11, 3.12, 3.13).
- Отправка покрытия в Codecov / Coveralls.
- Автодеплой (SSH / Kubernetes / облако) по тегу.

## Что читать дальше

- [Развёртывание в Docker](deployment.md)
- [ADR-0012: Docker и CI/CD](../adr/0012-docker-ci-cd.md)
- [Участие в разработке](contributing.md)
