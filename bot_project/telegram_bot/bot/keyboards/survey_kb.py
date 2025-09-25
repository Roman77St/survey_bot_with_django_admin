from aiogram import types
from aiogram.utils.keyboard import InlineKeyboardBuilder

kb_begin = InlineKeyboardBuilder()
kb_begin.add(types.InlineKeyboardButton(
    text='Начать опрос',
    callback_data='begin'
))

def get_keyboard(keys: int) -> types.InlineKeyboardMarkup:
    kb_q = InlineKeyboardBuilder()
    for i in range(1, keys+1):
        kb_q.add(types.InlineKeyboardButton(
            text=str(i),
            callback_data=str(i)
        ))
    kb_q.adjust(4, repeat=True)
    return kb_q.as_markup()
