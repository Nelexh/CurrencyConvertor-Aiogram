import asyncio

from aiogram import types, Router, F, Bot
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext

from keyboards.inline import get_callback_keyboard, get_MixInLine_keyboard, get_url_keyboard

from currency.data import get_current_currency, currency_base

user_private_router = Router()
user_private_router.message.filter(F.chat.type == 'private')

START_KEYBOARD = get_callback_keyboard(
    data=[
            {'text': 'Конвертор', 'callback': 'start_convertor'},
            {'text': 'О авторе', 'callback':'about_author'},
            {'text': 'Описание бота', 'callback': 'bot_description'},
            {'text': 'Информация о валютах', 'callback': 'currency_info'}
        ],
        sizes=(2, 2)
        )

AGAIN_CONVERTING_KEYBOARD = get_callback_keyboard(
    data=[
        {'text': 'Вернутся в меню⏪', 'callback': 'return_to_menu', 'style': 'danger'},
        {'text': 'Снова конвертировать🔄', 'callback': 'start_convertor', 'style': 'primary'}
    ],
    sizes=(1, 1)
)

RETURN_TO_MENU_KEYBOARD = get_callback_keyboard(
    data=[{'text': 'Вернутся в меню⏪', 'callback': 'return_to_menu', 'style': 'danger'}]
)


async def get_InLine_btns_for_base(data: str=None):
    data = [{'text': base, 'callback': f'base_{base}'} for item in currency_base for base in item.keys()]
    data.extend([{'text': 'Вернутся в меню⏪', 'callback': 'return_to_menu', 'style': 'danger'}])     

    return data
async def get_InLine_btns_for_quote(base: str):
    quotes = None
    for item in currency_base:
        if base in item:
            quotes = item[base]
            break
        
    data = [
        {'text': _quote, 'callback': f'quote_{_quote}'} 
        for _quote in quotes
    ]
    data.extend([{'text': 'Вернутся в меню⏪', 'callback': 'return_to_menu', 'style': 'danger'}])

    return data

class CurrencyState(StatesGroup):
    base = State()
    quote = State()
    quantity = State()

    # text = {
    #     'CurrencyState:base': {'text': 'Выберите валюту, стоимость которой ты хочешь узнать заново: ', 'markup': get_InLine_btns_for_base},
    #     'CurrencyState:quote':{'text': 'Выбери валюту, в которую ты хочешь конвертировать стоимость раннее выбранной тобой валюты заново: ', 'markup': get_InLine_btns_for_quote},
    #     'CurrencyState:quantity': {'text': 'Выбери количество, которое будет конвертированно. Для этого просто отправь мне цифру'}
    # }

GREETING_MESSAGE = str(
    'Привет! Я бот-конвертер валют. 💱\n' \
    '✨Помогу мгновенно узнать актуальный курс.\n'
    '✨Просто выбери нужную пару валют и кол-во (например, 100 USD).\n' \
    '✨Что бы начать работу со мной и ознакомится с моим функционал нажми на нужную тебе кнопку')
@user_private_router.message(CommandStart())
async def command_start_handler(message: types.Message):
    msg = await message.answer(
        GREETING_MESSAGE,
        reply_markup=START_KEYBOARD
    )
@user_private_router.callback_query(F.data == 'return_to_menu')
async def return_to_menu(callback: types.CallbackQuery, bot: Bot, state: FSMContext):
    await state.clear()
    await callback.answer('Вы возвращены в меню')

    # # delete and send new menu message
    # await callback.message.delete()
    # await command_start_handler(message=callback.message)

    # edit current message to menu message
    await callback.message.edit_text(
        GREETING_MESSAGE,
        reply_markup=START_KEYBOARD
    )


@user_private_router.callback_query(F.data == 'about_author')
async def about_author_handler(callback: types.CallbackQuery):
    await callback.message.edit_text(
        'Авторы бота:\n@nelexh - Основной автор, плейбой, миллиардер, филантроп',
        reply_markup=RETURN_TO_MENU_KEYBOARD
    )

@user_private_router.callback_query(F.data == 'bot_description')
async def about_author_handler(callback: types.CallbackQuery):
    await callback.message.edit_text(
        'Информация о боте:\nДанный бот является одним из моих самых первых самостоятельных проектов по написанию телеграм' \
        'ботов на aiogramе',
        reply_markup=RETURN_TO_MENU_KEYBOARD
    )

@user_private_router.callback_query(F.data == 'currency_info')
async def about_author_handler(callback: types.CallbackQuery):
    currencies = await get_current_currency(data=currency_base)

    titles = []
    last_base = None
    for item in currencies:
        base = item['base']
        if last_base != base:
            titles.append(f'<u>⬜ {base} ->: </u>')
        titles.append(f'<b>◻ {item['quote']} = {item['rate']}</b>')
        last_base = base
    # titles = '\n'.join([f'<u>{item['base']} - {item['quote']}</u> : <b>1 {item['base']} = {item['rate']} {item['quote']} </b>' for item in currencies])
    await callback.message.edit_text(
        f'Информация о доступные валютах 💲:\n' \
        f'{'\n'.join(titles)}',
        reply_markup=AGAIN_CONVERTING_KEYBOARD
    )


@user_private_router.callback_query(StateFilter(None), F.data == 'start_convertor')
async def get_base_currency(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(CurrencyState.base)
    data = await get_InLine_btns_for_base()
    await callback.message.edit_text(
        'Выбери валюту, стоимость которой ты хочешь узнать:', reply_markup=get_callback_keyboard(
        data=data, 
        sizes=(2, 1)
    ))

@user_private_router.callback_query(CurrencyState.base, F.data.startswith('base_'))
async def get_quote_currency(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(CurrencyState.quote)
    base = callback.data.split('_')[1]
    await state.update_data(base=base)

    data = await get_InLine_btns_for_quote(base)
    print(data)
    await callback.message.edit_text(
        'Выбери валюту, в которую ты хочешь конвертировать стоимость раннее выбранной тобой валюты: ', reply_markup=get_callback_keyboard(
        data=data, 
        sizes=(2, 1)
    ))

@user_private_router.callback_query(CurrencyState.quote, F.data.startswith('quote_'))
async def get_currency_quantity(callback: types.CallbackQuery, state: FSMContext):
    quote = callback.data.split('_')[1]
    await state.update_data(quote=quote)
    await state.set_state(CurrencyState.quantity)

    await callback.message.edit_text(
        "Выбери количество, которое будет конвертированно. Для этого просто отправь мне цифру" \
        "<blockquote> Воспользуйся кнопками ниже 🔽 </blockquote>",
        reply_markup=RETURN_TO_MENU_KEYBOARD
        )
    
    await state.update_data(last_msg_id=callback.message.message_id)

@user_private_router.message(CurrencyState.quantity)
async def send_converted_result(message: types.Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    last_msg_id = data['last_msg_id']
    await bot.delete_message(chat_id=message.chat.id, message_id=last_msg_id)
    await message.delete()

    text = message.text
    if ',' in text:
        text = message.text.replace(',', '.')

    try:
        amount = float(text)
        await state.update_data(quantity=amount)

        req = await get_current_currency(data=[{data['base']: (data['quote'], )}])
        print('succeful')
        
        base = data['base']
        quote = data['quote']
        rate = float(req[0]['rate'])
        price = round(amount * rate, 4)

        await message.answer(
            'Результаты вашего запроса по стоимости валюты:\n'\
            f'<u>{base} -> {quote}</u> \n {amount} <b>{base}</b> = {price} <b>{quote}</b> \n'\
            'Надеюсь вам понравилось работать со мной. В любой момент вы можете ко мне обращаться и я отвечу на ваш запрос\n' \
            '<blockquote>P.S. \n Если я включен)</blockquote>',
            reply_markup=AGAIN_CONVERTING_KEYBOARD
        )
        await state.clear()
    except ValueError:
        bot_msg = await message.answer(
            'Неверный формат!!!\nВведите целое или дробное число без букв!!!',
            reply_markup=RETURN_TO_MENU_KEYBOARD
            )
        await state.update_data(last_msg_id=bot_msg.message_id)
        return
