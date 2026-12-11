"""Конфигурация админки приложения blog."""
from django.contrib import admin

from .models import Category, Comment, Location, Post

admin.site.empty_value_display = 'Не задано'


class CategoryAdmin(admin.ModelAdmin):
    """Настройка отображения категорий в админке."""

    list_display = (
        'title',
        'slug',
        'is_published',
        'created_at',
    )
    list_editable = (
        'is_published',
    )
    search_fields = (
        'title',
    )
    list_filter = (
        'is_published',
        'created_at',
    )
    list_display_links = (
        'title',
    )


class LocationAdmin(admin.ModelAdmin):
    """Настройка отображения местоположений в админке."""

    list_display = (
        'name',
        'is_published',
        'created_at',
    )
    list_editable = (
        'is_published',
    )
    search_fields = (
        'name',
    )
    list_filter = (
        'is_published',
        'created_at',
    )
    list_display_links = (
        'name',
    )


class CommentInline(admin.TabularInline):
    """Встроенный блок комментариев на странице публикации."""

    model = Comment
    extra = 1
    fields = ('author', 'text', 'created_at')
    readonly_fields = ('created_at',)


class PostAdmin(admin.ModelAdmin):
    """Настройка отображения публикаций в админке."""

    list_display = (
        'title',
        'author',
        'category',
        'location',
        'pub_date',
        'is_published',
    )
    list_editable = (
        'is_published',
        'category',
        'location',
    )
    search_fields = (
        'title',
        'text',
    )
    list_filter = (
        'is_published',
        'category',
        'location',
        'pub_date',
    )
    list_display_links = (
        'title',
    )
    date_hierarchy = 'pub_date'
    autocomplete_fields = ('author',)
    readonly_fields = ('created_at',)
    inlines = (CommentInline,)
    actions = ('make_published', 'make_unpublished')

    @admin.action(description='Опубликовать выбранные записи')
    def make_published(self, request, queryset):
        """Публикует выбранные записи."""
        updated = queryset.update(is_published=True)
        self.message_user(request, f'Опубликовано записей: {updated}.')

    @admin.action(description='Снять с публикации выбранные записи')
    def make_unpublished(self, request, queryset):
        """Снимает с публикации выбранные записи."""
        updated = queryset.update(is_published=False)
        self.message_user(request, f'Снято с публикации: {updated}.')


class CommentAdmin(admin.ModelAdmin):
    """Настройка отображения комментариев в админке."""

    list_display = (
        'post',
        'author',
        'text',
        'created_at',
    )
    search_fields = (
        'text',
        'author__username',
    )
    list_filter = (
        'created_at',
    )
    list_display_links = (
        'post',
    )


admin.site.register(Category, CategoryAdmin)
admin.site.register(Location, LocationAdmin)
admin.site.register(Post, PostAdmin)
admin.site.register(Comment, CommentAdmin)
