from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from telegram_bot.bot.utils import get_or_create_user

router = Router()

@router.message(CommandStart())
async def start(message: Message):
    tg_user = message.from_user

    # Вызываем асинхронную функцию
    user_django, created = await get_or_create_user(
        tg_user_id=tg_user.id,
        tg_username=tg_user.username,
        first_name=tg_user.first_name,
        last_name=tg_user.last_name,
    )
    if created:
        await message.reply(f"🥳 Вы успешно зарегистрированы! Ваш Django user ID: {user_django.id}")
    else:
        await message.reply(f"👋 С возвращением, {user_django.username}!")
