#!/bin/sh
# Точка входа контейнера: применяет миграции, собирает статику,
# при необходимости наполняет базу демо-данными и запускает команду.
set -e

echo "→ Применяю миграции..."
python manage.py migrate --noinput

echo "→ Собираю статику..."
python manage.py collectstatic --noinput

# Демо-данные создаются только если задана переменная SEED_DEMO.
case "${SEED_DEMO:-}" in
    1|true|True|yes|on)
        echo "→ Наполняю базу демонстрационными данными..."
        python manage.py seed_demo
        ;;
esac

echo "→ Запускаю: $*"
exec "$@"
