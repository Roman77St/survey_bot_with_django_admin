import asyncio
import logging
from asgiref.sync import sync_to_async

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from telegram_bot.bot.middleware import DjangoUserMiddleware
from telegram_bot.models import BotSettings
from .handlers import survey_handler, admin_handlers

logging.basicConfig(level=logging.INFO)

def get_token():
    try:
        bots = BotSettings.objects.filter(is_active=True)
        if len(bots) > 1:
            raise ValueError('Активно более одного токена. Снимите в админке лишние галочки.')
        bot_settings = bots[0]
        return bot_settings.bot_token
    except BotSettings.DoesNotExist:
        print('⚠️ Активный токен бота не найден в админке!')
        return

def runbot():
    # Получаем токен из настроек Django
    BOT_TOKEN = get_token()

    # bot.ADMINS_LIST = []

    # Инициализируем aiogram
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    dp = Dispatcher()

    dp.update.middleware.register(DjangoUserMiddleware())

    dp.include_routers(survey_handler.router, admin_handlers.router)

    async def main():
        print(f'🚀 Запуск бота с токеном: {BOT_TOKEN[:5]}...')
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

    asyncio.run(main())