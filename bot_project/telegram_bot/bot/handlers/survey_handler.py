from asgiref.sync import sync_to_async

from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from django.contrib.auth.models import User


from telegram_bot.models import BotSettings, Question, Choice, Answer, TelegramProfile
from telegram_bot.bot.utils import get_or_create_user

router = Router()

# --- Вспомогательные функции (sync_to_async для ORM) ---

@sync_to_async
def get_active_survey():
    """Получает ID активного опроса из настроек бота."""
    active_settings = BotSettings.objects.get(is_active=True)
    return active_settings.active_survey


@sync_to_async
def get_first_question(survey_id):
    return Question.objects.filter(survey_id=survey_id).order_by('number').first()

@sync_to_async
def get_next_question(survey_id, current_number):
    try:
        return Question.objects.get(survey__id=survey_id, number=current_number + 1)
    except Question.DoesNotExist:
        return None

@sync_to_async
def get_question_by_number(survey_id, number):
    try:
        return Question.objects.get(survey__id=survey_id, number=number)
    except Question.DoesNotExist:
        return None

@sync_to_async
def get_choices_for_question(question):
    return list(question.choices.all())

@sync_to_async
def save_answer_sync(user_profile, question, answer_text=None, choice=None):
    Answer.objects.update_or_create(
        user=user_profile,
        question=question,
        defaults={
            'answer_text': answer_text,
            'choice': choice
        }
    )

class SurveyStates(StatesGroup):
    """
    Машина состояний для прохождения опросника.
    Состояние 'waiting_for_answer' используется для всех вопросов,
    но мы будем хранить текущий номер вопроса в контексте FSM.
    """
    waiting_for_answer = State()

    # --- Хендлеры aiogram ---
@router.message(CommandStart())
async def start_command(message: types.Message, user_django: User, state: FSMContext):
    # Убеждаемся, что пользователь зарегистрирован
    await get_or_create_user(
        tg_user_id=message.from_user.id,
        tg_username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )
    survey = await get_active_survey()

    await message.answer(f"Добрый день! {survey.description} Чтобы начать, введите /start_survey")

@router.message(Command("start_survey"))
async def start_survey_command(message: types.Message, user_django: User, state: FSMContext):

    survey = await get_active_survey()
    survey_id = survey.id

    # Сохраняем ID опроса в FSM контексте
    await state.update_data(survey_id=survey_id)

    first_question = await get_first_question(survey_id)
    if not first_question:
        await message.answer("Извините, опрос пока не доступен.")
        await state.clear()
        return

    # Устанавливаем начальное состояние
    await state.set_state(SurveyStates.waiting_for_answer)
    await state.update_data(current_question_number=first_question.number)

    # Отправляем первый вопрос
    await send_question(message, first_question)


async def send_question(message: types.Message, question: Question):
    """Отправляет вопрос в зависимости от его типа."""
    if question.question_type == 'text' or question.question_type == 'scale':
        await message.answer(question.question_text)
    elif question.question_type == 'choice':
        choices = await get_choices_for_question(question)
        if not choices:
            await message.answer(f"Вопрос №{question.number} без вариантов ответа. Пожалуйста, сообщите администратору.")
            return
        buttons = []
        for num_btn, choice in enumerate(choices, 1):
            # Используем сокращенный текст для кнопки
            button_text = f"№ {num_btn}" # Или любой другой краткий вариант
            buttons.append(InlineKeyboardButton(text=button_text, callback_data=f"choice_{choice.id}"))

        keyboard = InlineKeyboardMarkup(inline_keyboard=[buttons])

        # Отправляем вопрос и перечисляем варианты
        response_text = f"{question.question_text}\n\n**Варианты ответов:**\n"
        for i, choice in enumerate(choices, 1):
            response_text += f"{i}. {choice.choice_text}\n"

        await message.answer(response_text, reply_markup=keyboard, parse_mode='Markdown')

# --- Главный хендлер для ответов ---
async def process_any_answer(message: types.Message, user_django: User, state: FSMContext):
    """Обрабатывает текстовый ответ или оценку по шкале."""
    user_data = await state.get_data()
    current_question_number = user_data.get("current_question_number")

    if not current_question_number:
        return await message.answer("Извините, произошла ошибка. Пожалуйста, начните опрос заново: /start_survey")
    survey_id = (await state.get_data())['survey_id']
    question = await get_question_by_number(survey_id, current_question_number)

    if question.question_type == 'scale':
        try:
            rating = int(message.text)
            if not 1 <= rating <= 5:
                return await message.answer("Пожалуйста, введите число от 1 до 5.")
        except ValueError:
            return await message.answer("Пожалуйста, введите число.")
        await save_answer(user_django, question, message.text)

    elif question.question_type == 'text':
        if not message.text:
            return await message.answer("Пожалуйста, введите ваш ответ.")
        await save_answer(user_django, question, message.text)

    await continue_survey(message, user_django, state, current_question_number)


async def process_callback_answer(callback_query: types.CallbackQuery, user_django: User, state: FSMContext):
    """Обрабатывает ответы на вопросы с выбором."""
    await callback_query.answer() # Убираем "часики" с кнопки

    user_data = await state.get_data()
    current_question_number = user_data.get("current_question_number")
    survey_id = (await state.get_data())['survey_id']
    question = await get_question_by_number(survey_id, current_question_number)
    if not question or question.question_type != 'choice':
        return await callback_query.message.answer("Извините, это не вопрос с выбором.")

    choice_id = int(callback_query.data.split('_')[1])
    # Получаем объект Choice для сохранения
    try:
        choice = await sync_to_async(Choice.objects.get)(id=choice_id)
    except Choice.DoesNotExist:
        return await callback_query.message.answer("Извините, такой вариант ответа не найден.")

    await save_answer(user_django, question, choice=choice)

    # Переходим к следующему вопросу
    await continue_survey(callback_query.message, user_django, state, current_question_number)

async def continue_survey(message: types.Message, user_django: User, state: FSMContext, current_number: int):
    """Общая логика для перехода к следующему вопросу или завершения опроса."""
    survey_id = (await state.get_data())['survey_id']
    next_question = await get_next_question(survey_id, current_number)

    if next_question:
        await state.update_data(current_question_number=next_question.number)
        await send_question(message, next_question)
    else:
        # Опрос завершен
        await state.clear()
        await message.answer("Спасибо за прохождение опроса! Ваши ответы сохранены.")


async def save_answer(user_django: User, question: Question, answer_text=None, choice=None):
    user_profile = await sync_to_async(TelegramProfile.objects.get)(user=user_django)
    await save_answer_sync(user_profile, question, answer_text, choice)

router.message.register(process_any_answer, SurveyStates.waiting_for_answer)
router.callback_query.register(process_callback_answer, F.data.startswith("choice_"))
