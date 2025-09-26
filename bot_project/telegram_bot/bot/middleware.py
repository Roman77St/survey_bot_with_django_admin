# telegram_bot/middleware.py
from aiogram.types import Update
from aiogram.dispatcher.middlewares.base import BaseMiddleware

from telegram_bot.bot.utils import get_or_create_user

class DjangoUserMiddleware(BaseMiddleware):
    """
    Middleware для получения (или создания) объекта Django User
    и инъекции его в контекст (data) хендлера.
    """
    async def __call__(self, handler, event: Update, data):

        # Определяем, откуда брать данные пользователя (message, callback_query, etc.)
        if event.message:
            tg_user = event.message.from_user
        elif event.callback_query:
            tg_user = event.callback_query.from_user
        else:
            # Игнорируем обновления без пользователя (например, channel_post)
            return await handler(event, data)

        # Защита от системных сообщений, где from_user может отсутствовать
        if not tg_user:
             return await handler(event, data)

        # Вызываем асинхронную утилиту для работы с Django ORM
        django_user, created = await get_or_create_user(
            tg_user_id=tg_user.id,
            tg_username=tg_user.username,
            first_name=tg_user.first_name,
            last_name=tg_user.last_name
        )

        # 💡 Ключевой шаг: Внедряем объект User Django в контекст.
        # Теперь он будет доступен в хендлере как аргумент 'user_django'.
        data["user_django"] = django_user

        # Если нужно, можно добавить статус
        data["user_created"] = created

        # Продолжаем выполнение цепочки (к хендлеру)
        return await handler(event, data)