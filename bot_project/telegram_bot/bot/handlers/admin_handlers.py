from aiogram import Router, types, F

from telegram_bot.bot.utils import generate_excel_for_survey
# ORM обертки для получения данных (можно импортировать из survey_handlers)
from telegram_bot.bot.handlers.survey_handler import get_active_survey
from django.contrib.auth.models import User

# Инициализация роутера для административных команд
router = Router()

@router.message(F.text == "/result")
async def result_command(message: types.Message, user_django: User):
    """Генерирует Excel-файл с результатами активного опроса и отправляет его."""

    # 1. ПРОВЕРКА АДМИНИСТРАТОРА (Обязательно!)
    # Используем is_superuser для ограничения доступа
    if not user_django.is_superuser:
        print(user_django)
        await message.answer("У вас нет прав для выполнения этой команды.")
        return

    await message.answer("⏳ Начинаю формирование отчета. Пожалуйста, подождите...")

    # 2. Получаем ID активного опроса
    survey = await get_active_survey()
    survey_id = survey.id

    if not survey_id:
        await message.answer("🛑 Отчет не может быть сформирован: нет активного опроса.")
        return

    # 3. Асинхронно генерируем Excel (функция из utils.py)
    excel_data, filename = await generate_excel_for_survey(survey_id)

    if excel_data:
        # 4. Отправляем файл
        file_to_send = types.input_file.BufferedInputFile(
            excel_data.getvalue(),
            filename=filename
        )
        await message.answer_document(
            document=file_to_send,
            caption="✅ Отчет по активному опросу готов!"
        )
    else:
        await message.answer("❌ Не удалось сформировать отчет. Возможно, нет ответов.")