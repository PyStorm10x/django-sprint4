"""
Корневая маршрутизация проекта «Блогикум».

Подключает маршруты приложений, админку, аутентификацию, карту сайта,
RSS-фид и обработчики ошибок.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from blog.feeds import LatestPostsFeed
from blog.sitemaps import CategorySitemap, PostSitemap
from blog.views import RegistrationView

sitemaps = {
    'posts': PostSitemap,
    'categories': CategorySitemap,
}

urlpatterns = [
    path('', include('blog.urls', namespace='blog')),
    path('', include('interactions.urls', namespace='interactions')),
    path('pages/', include('pages.urls', namespace='pages')),
    path('admin/', admin.site.urls),
    path('auth/', include('django.contrib.auth.urls')),
    path(
        'auth/registration/',
        RegistrationView.as_view(),
        name='registration',
    ),
    path(
        'sitemap.xml',
        sitemap,
        {'sitemaps': sitemaps},
        name='django.contrib.sitemaps.views.sitemap',
    ),
    path('feeds/latest/', LatestPostsFeed(), name='latest_posts_feed'),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )


handler404 = 'blog.views.page_not_found'
handler403 = 'blog.views.csrf_failure'
handler500 = 'blog.views.server_error'
