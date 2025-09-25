from django.db import models
from django.contrib.auth.models import User

class BotSettings(models.Model):
    bot_token = models.CharField(max_length=100, unique=True, verbose_name='Токен бота',
                                 help_text='Введите токен, полученный от @BotFather')
    is_active = models.BooleanField(default=False, verbose_name='Бот активен',
                                    help_text="Включить или отключить обработку сообщений")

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
        return f"@{self.telegram_username} - Профиль для {self.user.username}"

    class Meta:
        verbose_name = "Профиль Telegram"
        verbose_name_plural = "Профили Telegram"