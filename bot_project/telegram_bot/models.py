from django.db import models
from django.contrib.auth.models import User

class Survey(models.Model):
    """Модель для хранения отдельного опросника."""
    name = models.CharField(max_length=255, verbose_name="Название Опроса")
    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Опрос"
        verbose_name_plural = "Опросы"

class BotSettings(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название бота', blank=True)
    description = models.TextField(verbose_name='описание бота', blank=True)
    bot_token = models.CharField(max_length=100, unique=True, verbose_name='Токен бота',
                                 help_text='Введите токен, полученный от @BotFather')
    is_active = models.BooleanField(default=False, verbose_name='Бот активен',
                                    help_text="Включить или отключить обработку сообщений")

    active_survey = models.ForeignKey(
        Survey,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Активный Опрос",
        help_text="Выберите, какой опрос будет запущен командой /start_survey"
    )

    class Meta:
        verbose_name = "Настройка Бота"
        verbose_name_plural = "Настройки Ботов"

class TelegramProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE,
        related_name='telegram_profile',
        verbose_name='Пользователь',
        )
    telegram_id = models.BigIntegerField(
        unique=True,
        verbose_name="Telegram ID",
        help_text="Уникальный числовой идентификатор пользователя Telegram."
    )
    telegram_username = models.CharField(
        max_length=150,
        unique=True,
        null=True,
        blank=True,
        verbose_name="Telegram Username",
        help_text="Username пользователя Telegram (без @)."
    )
    registered_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата регистрации в боте"
    )
    is_admin = models.BooleanField(default=False, verbose_name='Админ бота',
                                help_text="Установить админом бота")

    def __str__(self):
        return f"@{self.telegram_username}"

    class Meta:
        verbose_name = "Профиль Telegram"
        verbose_name_plural = "Профили Telegram"

class Question(models.Model):
    """Модель для хранения вопросов опросника."""

    QUESTION_TYPES = (
        ('text', 'Текстовый ответ'),
        ('choice', 'Выбор из списка'),
        ('scale', 'Оценка по шкале (1-5)'),
    )

    number = models.PositiveIntegerField(verbose_name="Порядковый номер")
    question_text = models.TextField(verbose_name="Текст вопроса")
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES, default='text', verbose_name="Тип вопроса")
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='questions', verbose_name="Опрос")

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ['number']
        # Уникальность номера только в пределах одного опроса
        unique_together = (('survey', 'number'),)

    def __str__(self):
        return f"№{self.number}. {self.question_text[:50]}..."

class Choice(models.Model):
    """Модель для вариантов ответа на вопрос с выбором."""

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='choices',
        verbose_name="Вопрос"
    )
    choice_text = models.CharField(
        max_length=255,
        verbose_name="Текст варианта ответа"
    )

    class Meta:
        verbose_name = "Вариант ответа"
        verbose_name_plural = "Варианты ответа"

    def __str__(self):
        return f"{self.question.number}. {self.choice_text[:50]}"

class Answer(models.Model):
    """Модель для хранения ответов пользователя."""
    user = models.ForeignKey(
        TelegramProfile,
        on_delete=models.CASCADE,
        verbose_name="Пользователь"
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        verbose_name="Вопрос"
    )
    answer_text = models.TextField(
        null=True,
        blank=True,
        verbose_name="Текст ответа"
    )
    choice = models.ForeignKey(
        Choice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Выбранный вариант ответа"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата ответа"
    )

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"
        # Гарантируем, что у одного пользователя может быть только один ответ на каждый вопрос
        unique_together = ('user', 'question')

    def __str__(self):
        return f"Ответ пользователя {self.user.telegram_username} на вопрос {self.question.number}"
