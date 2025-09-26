from django.contrib import admin
from django.urls import path

# Изменяем заголовки админки
admin.site.site_header = "Управление ботом"
admin.site.site_title = "Панель управления ботом"
admin.site.index_title = "Добро пожаловать в панель управления ботом"

urlpatterns = [
    path('admin/', admin.site.urls),
    ]
