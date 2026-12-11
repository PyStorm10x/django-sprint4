"""Management-команда наполнения базы качественным демо-контентом."""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from blog.models import Category, Comment, Location, Post
from interactions.models import Reaction, Tag

User = get_user_model()

CATEGORIES = [
    ('news', 'Новости'),
    ('tech', 'Технологии'),
    ('travel', 'Путешествия'),
    ('food', 'Кулинария'),
    ('sport', 'Спорт'),
    ('health', 'Здоровье'),
]

LOCATIONS = [
    'Москва',
    'Санкт-Петербург',
    'Казань',
    'Сочи',
    'Новосибирск',
]

AUTHORS = [
    ('anna', 'Анна', 'Петрова'),
    ('ivan', 'Иван', 'Соколов'),
    ('maria', 'Мария', 'Кузнецова'),
    ('dmitry', 'Дмитрий', 'Волков'),
    ('elena', 'Елена', 'Морозова'),
]

TAGS = [
    ('python', 'Python'),
    ('django', 'Django'),
    ('books', 'Книги'),
    ('cinema', 'Кино'),
    ('recipes', 'Рецепты'),
    ('health', 'Здоровье'),
    ('travel', 'Путешествия'),
    ('sport', 'Спорт'),
    ('career', 'Карьера'),
    ('photo', 'Фотография'),
]

POSTS = [
    {
        'title': (
            'Почему Django остаётся надёжным выбором для бэкенда'
        ),
        'text': (
            'Django прошёл проверку временем и до сих пор закрывает '
            'большинство задач веб-разработки «из коробки»: ORM, '
            'админка, аутентификация и маршрутизация. В этой заметке '
            'я собрал причины, по которым выбираю его для новых '
            'проектов, и сравнил с более лёгкими фреймворками.'
        ),
        'category': 'tech',
        'tags': ['python', 'django'],
        'author': 'ivan',
        'location': 'Москва',
        'days_ago': 1,
    },
    {
        'title': 'Современные подходы к тестированию Django-приложений',
        'text': (
            'Хорошее покрытие тестами экономит дни отладки. Разбираю, '
            'как организовать тесты с pytest-django, использовать '
            'фикстуры и писать понятные сценарии для моделей и '
            'представлений.'
        ),
        'category': 'tech',
        'tags': ['python', 'django'],
        'author': 'dmitry',
        'location': 'Санкт-Петербург',
        'days_ago': 3,
    },
    {
        'title': 'Три дня в Казани: маршрут для тех, кто впервые',
        'text': (
            'Казань удивляет сочетанием культур: белокаменный кремль, '
            'мечеть Кул-Шариф и старинные улочки рядом с современными '
            'набережными. Делюсь готовым маршрутом на три дня и '
            'подсказываю, где вкусно поесть.'
        ),
        'category': 'travel',
        'tags': ['travel', 'photo'],
        'author': 'anna',
        'location': 'Казань',
        'days_ago': 5,
    },
    {
        'title': 'Осенний Петербург: как поймать идеальный свет',
        'text': (
            'Петербургской осенью свет меняется каждые десять минут. '
            'Рассказываю, во сколько выходить на набережную, где искать '
            'отражения и как не замёрзнуть в ожидании заката.'
        ),
        'category': 'travel',
        'tags': ['travel', 'photo'],
        'author': 'elena',
        'location': 'Санкт-Петербург',
        'days_ago': 6,
    },
    {
        'title': 'Домашний борщ: классический рецепт',
        'text': (
            'Настоящий борщ не терпит спешки. Делюсь рецептом, который '
            'в нашей семье передаётся уже три поколения: наваристый '
            'бульон, правильная зажарка и щепотка терпения.'
        ),
        'category': 'food',
        'tags': ['recipes'],
        'author': 'maria',
        'location': 'Новосибирск',
        'days_ago': 7,
    },
    {
        'title': 'Пять идей для полезного завтрака за десять минут',
        'text': (
            'Утренний приём пищи задаёт настроение на весь день. '
            'Собрала пять быстрых рецептов, которые готовятся за десять '
            'минут и при этом дают заряд энергии до обеда.'
        ),
        'category': 'food',
        'tags': ['recipes', 'health'],
        'author': 'anna',
        'location': 'Москва',
        'days_ago': 9,
    },
    {
        'title': 'Как начать бегать и не бросить через неделю',
        'text': (
            'Большинство новичков бросают бег из-за слишком высоких '
            'ожиданий. Рассказываю про правило десяти процентов, '
            'правильную разминку и то, как превратить пробежки в '
            'полезную привычку.'
        ),
        'category': 'sport',
        'tags': ['sport', 'health'],
        'author': 'dmitry',
        'location': 'Сочи',
        'days_ago': 11,
    },
    {
        'title': 'Сон и продуктивность: что говорят исследования',
        'text': (
            'Недосып бьёт по вниманию сильнее, чем кажется. Разбираю, '
            'сколько часов сна нужно взрослому человеку, как настроить '
            'режим и почему телефон лучше оставлять за дверью спальни.'
        ),
        'category': 'health',
        'tags': ['health'],
        'author': 'elena',
        'location': 'Москва',
        'days_ago': 12,
    },
    {
        'title': 'Вышла новая версия Python: что важно знать',
        'text': (
            'В свежем релизе улучшили производительность интерпретатора '
            'и доработали стандартную библиотеку. Отмечаю изменения, '
            'которые стоит учитывать при обновлении проектов.'
        ),
        'category': 'news',
        'tags': ['python'],
        'author': 'ivan',
        'location': 'Санкт-Петербург',
        'days_ago': 2,
    },
    {
        'title': 'Как выгорание влияет на команду и что с этим делать',
        'text': (
            'Выгорание одного сотрудника часто тянет за собой всю '
            'команду. Делюсь признаками, на которые стоит обращать '
            'внимание, и простыми шагами для профилактики.'
        ),
        'category': 'news',
        'tags': ['career'],
        'author': 'maria',
        'location': 'Новосибирск',
        'days_ago': 4,
    },
    {
        'title': 'Пять книг о программировании, которые стоит прочитать',
        'text': (
            'Техническая литература бывает разной: от чистого '
            'справочника до почти художественных историй. Собрала пять '
            'книг, которые изменили мой взгляд на разработку.'
        ),
        'category': 'tech',
        'tags': ['books', 'career'],
        'author': 'anna',
        'location': 'Москва',
        'days_ago': 14,
    },
    {
        'title': 'Как собрать лёгкий рюкзак для недельной поездки',
        'text': (
            'Половина вещей в поездке обычно остаётся неиспользованной. '
            'Показываю, как собрать рюкзак на неделю, который '
            'помещается в ручную кладь, и не забыть самое важное.'
        ),
        'category': 'travel',
        'tags': ['travel'],
        'author': 'dmitry',
        'location': 'Сочи',
        'days_ago': 16,
    },
    {
        'title': 'Сырники, которые не разваливаются на сковороде',
        'text': (
            'Секрет плотных сырников — правильное соотношение творога и '
            'муки. Рассказываю, как выбрать творог и почему тесто стоит '
            'охладить перед жаркой.'
        ),
        'category': 'food',
        'tags': ['recipes'],
        'author': 'elena',
        'location': 'Казань',
        'days_ago': 18,
    },
    {
        'title': 'Домашняя тренировка без инвентаря: базовый комплекс',
        'text': (
            'Не всегда есть время идти в зал. Показываю комплекс из '
            'шести упражнений, который занимает двадцать минут и '
            'тренирует всё тело прямо дома.'
        ),
        'category': 'sport',
        'tags': ['sport'],
        'author': 'ivan',
        'location': 'Москва',
        'days_ago': 20,
    },
]

COMMENTS = [
    'Спасибо, очень полезно! Особенно про разминку.',
    'Сохранила в закладки, обязательно попробую.',
    'А если нет нужного инвентаря, чем заменить?',
    'Полностью согласен, сам прошёл через это.',
    'Классный материал, побольше бы таких статей.',
    'У меня получилось с первого раза, спасибо!',
    'Интересный взгляд, но есть и другая точка зрения.',
    'Как раз искал подобное, спасибо автору.',
    'Добавлю от себя: важно не торопиться.',
    'Отличный текст, захотелось попробовать самому.',
]


class Command(BaseCommand):
    """Создаёт реалистичный демонстрационный контент блога."""

    help = (
        'Создаёт демонстрационные категории, авторов, теги, публикации '
        'и комментарии с осмысленным содержимым.'
    )

    def handle(self, *args, **options):
        """Создаёт демонстрационные данные и выводит итог."""
        self.stdout.write('Готовлю демонстрационный контент...')
        authors = self._create_authors()
        categories = self._create_categories()
        locations = self._create_locations()
        tags = self._create_tags()

        self._reset_demo_posts(authors)

        posts = self._create_posts(
            authors, categories, locations, tags
        )
        self._create_comments(posts, authors)

        self.stdout.write(self.style.SUCCESS(
            f'Готово: {len(posts)} публикаций, '
            f'{Comment.objects.count()} комментариев.'
        ))

    def _create_authors(self):
        """Создаёт авторов и возвращает словарь по имени пользователя."""
        authors = {}
        for username, first_name, last_name in AUTHORS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': f'{username}@example.com',
                },
            )
            if created:
                user.set_password('demo12345')
                user.save()
            authors[username] = user
        return authors

    def _create_categories(self):
        """Создаёт категории и возвращает словарь по slug."""
        categories = {}
        for slug, title in CATEGORIES:
            category, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={
                    'title': title,
                    'description': f'Публикации на тему «{title}».',
                },
            )
            categories[slug] = category
        return categories

    def _create_locations(self):
        """Создаёт местоположения и возвращает словарь по названию."""
        locations = {}
        for name in LOCATIONS:
            location, _ = Location.objects.get_or_create(name=name)
            locations[name] = location
        return locations

    def _create_tags(self):
        """Создаёт теги и возвращает словарь по slug."""
        tags = {}
        for slug, title in TAGS:
            tag, _ = Tag.objects.get_or_create(
                slug=slug,
                defaults={'title': title},
            )
            tags[slug] = tag
        return tags

    def _reset_demo_posts(self, authors):
        """Удаляет прежние демонстрационные посты, комментарии и реакции."""
        usernames = list(authors.keys())
        Post.objects.filter(author__username__in=usernames).delete()
        Comment.objects.filter(author__username__in=usernames).delete()
        Reaction.objects.filter(user__username__in=usernames).delete()

    def _create_posts(self, authors, categories, locations, tags):
        """Создаёт публикации с тегами и возвращает их список."""
        posts = []
        now = timezone.now()
        for data in POSTS:
            post = Post.objects.create(
                title=data['title'],
                text=data['text'],
                pub_date=now - timedelta(days=data['days_ago']),
                author=authors[data['author']],
                category=categories[data['category']],
                location=locations[data['location']],
                is_published=True,
            )
            post.tags.set([tags[slug] for slug in data['tags']])
            posts.append(post)
        return posts

    def _create_comments(self, posts, authors):
        """Создаёт комментарии к публикациям."""
        author_list = list(authors.values())
        for index, post in enumerate(posts):
            for offset in range((index % 3) + 1):
                Comment.objects.create(
                    post=post,
                    author=author_list[(index + offset) % len(author_list)],
                    text=COMMENTS[(index + offset) % len(COMMENTS)],
                )
