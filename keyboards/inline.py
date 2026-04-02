from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

def get_callback_keyboard(
        *,
        data: list[dict],
        sizes: tuple[int] = (2,)
        ):
    kb = InlineKeyboardBuilder()
    for btn in data:
        text = btn.get('text')
        callback = btn.get('callback')
        style = btn.get('style')
        kb.add(InlineKeyboardButton(text=text, callback_data=callback, style=style))

    return kb.adjust(*sizes).as_markup()

def get_url_keyboard(
        *,
        data: list[dict],
        sizes: tuple[int] = (2,)
        ):
    kb = InlineKeyboardBuilder()
    for btn in data:
        text = btn.get('text')
        url = btn.get('url')
        style = btn.get('style')
        kb.add(InlineKeyboardButton(text=text, url=url, style=style))

    return kb.adjust(*sizes).as_markup()

def get_MixInLine_keyboard(
        *,
        data: list[dict],
        sizes: tuple[int] = (2,)
        ):
    kb = InlineKeyboardBuilder()
    for btn in data:
        text = btn.get('text')
        callback = btn.get('callback')
        url = btn.get('url')
        style = btn.get('style')
        if callback:
            kb.add(InlineKeyboardButton(text=text, callback_data=callback, style=style))
        elif url:
            kb.add(InlineKeyboardButton(text=text, url=url, style=style))

    return kb.adjust(*sizes).as_markup()