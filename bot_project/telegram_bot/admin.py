from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import BotSettings, Survey, TelegramProfile, Question, Choice, Answer

@admin.register(BotSettings)
class BotSettingsAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'description', 'active_survey', 'bot_token']
    list_editable = ['is_active']

# Создание Inline-формы для профиля Telegram
class TelegramProfileInline(admin.StackedInline):
    model = TelegramProfile
    can_delete = False  # Не разрешаем удалять профиль отдельно от пользователя
    verbose_name_plural = 'Профиль Telegram'
    fields = ('telegram_id', 'telegram_username', 'registered_at')
    readonly_fields = ('registered_at', 'telegram_id') # Не меняем ID через админку

# Расширение стандартной админки пользователя Django
class UserAdmin(BaseUserAdmin):
    inlines = [TelegramProfileInline]
    # Добавление Telegram ID в список отображаемых полей (опционально)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_telegram_id')

    def get_telegram_id(self, obj):
        try:
            return obj.telegram_profile.telegram_id
        except TelegramProfile.DoesNotExist:
            return None

    get_telegram_id.short_description = 'Telegram ID'
    get_telegram_id.admin_order_field = 'telegram_profile__telegram_id' # Сортировка по ID

# Перерегистрация модели User
admin.site.unregister(User) # Сначала удаляем стандартную регистрацию
admin.site.register(User, UserAdmin) # Регистрируем наш расширенный класс


# Inline-форма для вариантов ответа
class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 0  # Количество пустых форм

# Настройки для админки вопросов
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('number', 'question_text', 'question_type', 'survey')
    search_fields = ('question_text', 'survey')
    inlines = [ChoiceInline]
    list_filter = ['survey']

# Настройки для админки ответов
@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_filter = ['user__telegram_username', 'question__survey__name']
    list_display = ('user', 'question', 'display_answer', 'created_at', 'question__survey__name')
    ordering = ['user', 'question']

    def display_answer(self, obj):
        # Отображает текст или вариант ответа в зависимости от типа
        if obj.choice:
            return obj.choice.choice_text
        return obj.answer_text
    display_answer.short_description = 'Ответ'

@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    actions = ['make_active_survey']