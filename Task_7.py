import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, Message
import random
import threading

BOT_TOKEN = '8785753668:AAG8TKVrGnwPzKA0pLjE1pLTnG21wFC89d4'
bot = telebot.TeleBot(BOT_TOKEN)

# Словарь для хранения активных таймеров пользователей
active_timers = {}

BTN_DICE_CMD = '/dice'
BTN_TIMER_CMD = '/timer'

BTN_DICE_1D6 = 'кинуть один шестигранный кубик'
BTN_DICE_2D6 = 'кинуть 2 шестигранных кубика одновременно'
BTN_DICE_1D20 = 'кинуть 20-гранный кубик'

BTN_TIME_30S = '30 секунд'
BTN_TIME_1M = '1 минута'
BTN_TIME_5M = '5 минут'

BTN_BACK = 'вернуться назад'
BTN_CLOSE_CMD = '/close'


def get_main_menu() -> ReplyKeyboardMarkup:
    # Возвращает стартовую клавиатуру.
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton(BTN_DICE_CMD), KeyboardButton(BTN_TIMER_CMD))
    return markup


def get_dice_menu() -> ReplyKeyboardMarkup:
    # Возвращает клавиатуру для бросков кубиков.
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    markup.add(
        KeyboardButton(BTN_DICE_1D6),
        KeyboardButton(BTN_DICE_2D6),
        KeyboardButton(BTN_DICE_1D20),
        KeyboardButton(BTN_BACK)
    )
    return markup


def get_timer_menu() -> ReplyKeyboardMarkup:
    # Возвращает клавиатуру для выбора таймера.
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    markup.add(
        KeyboardButton(BTN_TIME_30S),
        KeyboardButton(BTN_TIME_1M),
        KeyboardButton(BTN_TIME_5M),
        KeyboardButton(BTN_BACK)
    )
    return markup


def get_close_menu() -> ReplyKeyboardMarkup:
    # Возвращает клавиатуру с кнопкой отмены таймера.
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton(BTN_CLOSE_CMD))
    return markup


def timer_expired(chat_id: int, time_text: str) -> None:
    # Функция, которая вызывается по истечении времени таймера.
    if chat_id in active_timers:
        del active_timers[chat_id]

    bot.send_message(
        chat_id,
        f"{time_text} истекло",
        reply_markup=get_main_menu()
    )


def start_timer(chat_id: int, seconds: int, time_text: str) -> None:
    # Запускает таймер в отдельном потоке.
    if chat_id in active_timers:
        active_timers[chat_id].cancel()

    timer = threading.Timer(seconds, timer_expired, args=(chat_id, time_text))
    timer.start()
    active_timers[chat_id] = timer

    bot.send_message(
        chat_id,
        f"Засекли {time_text}",
        reply_markup=get_close_menu()
    )


@bot.message_handler(commands=['start'])
def cmd_start(message: Message) -> None:
    # Обработчик команды /start.
    bot.send_message(
        message.chat.id,
        "Выберите функцию:",
        reply_markup=get_main_menu()
    )


@bot.message_handler(commands=['dice'])
def cmd_dice(message: Message) -> None:
    # Обработчик команды /dice.
    bot.send_message(
        message.chat.id,
        "Выберите, какие кубики нужно бросить:",
        reply_markup=get_dice_menu()
    )


@bot.message_handler(commands=['timer'])
def cmd_timer(message: Message) -> None:
    # Обработчик команды /timer.
    bot.send_message(
        message.chat.id,
        "Выберите время для таймера:",
        reply_markup=get_timer_menu()
    )


@bot.message_handler(commands=['close'])
def cmd_close(message: Message) -> None:
    # Обработчик команды /close.
    chat_id = message.chat.id
    if chat_id in active_timers:
        active_timers[chat_id].cancel()
        del active_timers[chat_id]
        bot.send_message(
            chat_id,
            "Таймер сброшен.",
            reply_markup=get_main_menu()
        )
    else:
        bot.send_message(
            chat_id,
            "У вас нет активных таймеров.",
            reply_markup=get_main_menu()
        )


@bot.message_handler(content_types=['text'])
def handle_text(message: Message) -> None:
    # Обрабатывает нажатия на текстовые кнопки клавиатур.
    text = message.text
    chat_id = message.chat.id

    # Навигация
    if text == BTN_BACK:
        bot.send_message(chat_id, "Главное меню:", reply_markup=get_main_menu())

    # Логика кубиков
    elif text == BTN_DICE_1D6:
        result = random.randint(1, 6)
        bot.send_message(chat_id, f"Результат: {result}")

    elif text == BTN_DICE_2D6:
        res1 = random.randint(1, 6)
        res2 = random.randint(1, 6)
        bot.send_message(chat_id, f"Результат: {res1} и {res2}")

    elif text == BTN_DICE_1D20:
        result = random.randint(1, 20)
        bot.send_message(chat_id, f"Результат: {result}")

    # Логика таймеров
    elif text == BTN_TIME_30S:
        start_timer(chat_id, 30, BTN_TIME_30S)

    elif text == BTN_TIME_1M:
        start_timer(chat_id, 60, BTN_TIME_1M)

    elif text == BTN_TIME_5M:
        start_timer(chat_id, 300, BTN_TIME_5M)


def main():
    active_timers.clear()
    bot.polling(none_stop=True)


main()
