from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from telegram_bot.bot.keyboards import survey_kb
from telegram_bot.bot.database.data import get_text, get_user_answers
from telegram_bot.bot.database.requests import set_user, set_result

router = Router()


class Register(StatesGroup):
    q_0 = State()
    q_1 = State()
    q_2 = State()
    q_3 = State()
    q_4 = State()
    q_5 = State()
    q_6 = State()
    q_7 = State()
    q_8 = State()
    q_9 = State()
    q_10 = State()
    q_11 = State()

@router.message(Command("start"))
async def start(message: Message, state: FSMContext):
    await set_user(message.from_user.id, message.from_user.full_name)
    await state.set_state(Register.q_0)
    await message.answer(
        '''Уважаемый коллега!
Просим вас ответить на вопросы о периоде адаптации в сервисном центре (первые 3 месяца работы).
Мы стремимся к высокому качеству во всем. Ваша обратная связь поможет нам развивать и повышать качество процесса адаптации для новых сотрудников.
 
С уважением,
Сервисный центр по контрактной работе''',
        reply_markup=survey_kb.kb_begin.as_markup(),
    )

@router.callback_query(Register.q_0)
async def q_1(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.q_1)
    await callback.message.answer(
        text=get_text(question=1),
        reply_markup=survey_kb.get_keyboard(5),
    )
    await callback.answer()

@router.callback_query(Register.q_1)
async def q_2(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.q_2)
    await state.update_data(q_1=callback.data)
    await callback.message.answer(
        text=get_text(question=2),
        reply_markup=survey_kb.get_keyboard(3),
    )
    await callback.answer()


@router.callback_query(Register.q_2)
async def q_3(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.q_3)
    await state.update_data(q_2=callback.data)
    await callback.message.answer(
        text=get_text(question=3),
        reply_markup=survey_kb.get_keyboard(3),
    )
    await callback.answer()

@router.callback_query(Register.q_3)
async def q_4(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.q_4)
    await state.update_data(q_3=callback.data)
    await callback.message.answer(
        text=get_text(question=4),
        reply_markup=survey_kb.get_keyboard(3),
    )
    await callback.answer()

@router.callback_query(Register.q_4)
async def q_5(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.q_5)
    await state.update_data(q_4=callback.data)
    await callback.message.answer(
        text=get_text(question=5),
        reply_markup=survey_kb.get_keyboard(5),
    )
    await callback.answer()

@router.callback_query(Register.q_5)
async def q_6(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.q_6)
    await state.update_data(q_5=callback.data)
    await callback.message.answer(
        text=get_text(question=6),
        reply_markup=survey_kb.get_keyboard(3),
    )
    await callback.answer()

@router.callback_query(Register.q_6)
async def q_7(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.q_7)
    await state.update_data(q_6=callback.data)
    await callback.message.answer(
        text=get_text(question=7),
        reply_markup=survey_kb.get_keyboard(3),
    )
    await callback.answer()

@router.callback_query(Register.q_7)
async def q_8(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.q_8)
    await state.update_data(q_7=callback.data)
    await callback.message.answer(
        text=get_text(question=8),
        reply_markup=survey_kb.get_keyboard(5),
    )
    await callback.answer()

@router.callback_query(Register.q_8)
async def q_9(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.q_9)
    await state.update_data(q_8=callback.data)
    await callback.message.answer(
        text=get_text(question=9),
    )
    await callback.answer('Напишите в чате')

@router.message(Register.q_9)
async def q_10(message: Message, state: FSMContext):
    await state.set_state(Register.q_10)
    await state.update_data(q_9=message.text)
    await message.answer(
        text=get_text(question=10),
    )

@router.message(Register.q_10)
async def q_11(message: Message, state: FSMContext):
    await state.set_state(Register.q_11)
    await state.update_data(q_10=message.text)
    await message.answer(
        text=get_text(question=11),
    )

@router.message(Register.q_11)
async def q_end(message: Message, bot: Bot, state: FSMContext):
    await state.update_data(q_11=message.text)
    user = message.from_user.full_name
    data = await state.get_data()
    data_from_user = get_user_answers(data)
    await set_result(message.from_user.id, data)
    data_from_user = f'<b>{user}</b>\n\n{data_from_user}'
    await bot.send_message(chat_id=bot.ADMINS_LIST[0], text=data_from_user)
    await message.answer(text='Благодарим за участие!\nНадеемся ваша дальнейшая работа в компании принесет вам интересные проекты и богатый опыт!')
    await state.clear()