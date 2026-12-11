"""Маршруты приложения interactions."""
from django.urls import path

from . import views

app_name = 'interactions'

urlpatterns = [
    path('tags/<slug:slug>/', views.TagListView.as_view(), name='tag'),
    path(
        'reactions/<str:content_type>/<int:object_id>/toggle/',
        views.toggle_reaction,
        name='toggle_reaction',
    ),
]
