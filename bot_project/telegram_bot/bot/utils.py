from asgiref.sync import sync_to_async
from django.contrib.auth.models import User
from telegram_bot.models import TelegramProfile # Импортируем вашу модель

@sync_to_async
def get_or_create_user(tg_user_id, tg_username, first_name, last_name):

    try:
        # Пытаемся найти профиль по Telegram ID
        profile = TelegramProfile.objects.select_related('user').get(telegram_id=tg_user_id)
        user = profile.user
        created = False

        # Обновляем username, если он изменился
        if tg_username != profile.telegram_username:
            profile.telegram_username = tg_username
            profile.save()

    except TelegramProfile.DoesNotExist:
        # Профиль не найден, создаем нового пользователя

        # Генерация уникального username для Django, если в Telegram он отсутствуе
        username = tg_username if tg_username else f"tg_user_{tg_user_id}"
        # Убедимся, что username уникален, на случай, если кто-то зарегистрировался
        # с таким же tg_user_ID, но без username
        if User.objects.filter(username=username).exists():
             username = f"tg_user_{tg_user_id}"
        # Создаем пользователя Django
        user = User.objects.create_user(
            username=username,
            first_name=first_name or '',
            last_name=last_name or '',
            # Пароль не нужен для бот-юзеров, но Django требует его.
            # Можно использовать set_unusable_password()
        )
        user.set_unusable_password()
        user.save()

        # Создаем связанный профиль Telegram
        TelegramProfile.objects.create(
            user=user,
            telegram_id=tg_user_id,
            telegram_username=tg_username
        )
        created = True

    return user, created
