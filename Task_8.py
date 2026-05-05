import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, Message

BOT_TOKEN = '8785753668:AAG8TKVrGnwPzKA0pLjE1pLTnG21wFC89d4'
bot = telebot.TeleBot(BOT_TOKEN)

# Словарь для хранения текущего состояния пользователя
user_states: dict[int, str] = {}

HALL_1 = 'hall_1'
HALL_2 = 'hall_2'
HALL_3 = 'hall_3'
HALL_4 = 'hall_4'

BTN_TO_H1 = "Перейти в Зал 1"
BTN_TO_H2 = "Перейти в Зал 2"
BTN_TO_H3 = "Перейти в Зал 3"
BTN_TO_H4 = "Перейти в Зал 4"
BTN_EXIT = "Выход"

# Структура данных музея
MUSEUM_DATA = {
    HALL_1: {
        "description": "В данном зале представлено искусство Древнего мира и Античности.",
        "navigation_text": "Доступные направления:\n• Зал 2 — Искусство Средневековья\n• Выход — покинуть музей",
        "transitions": {
            BTN_TO_H2: HALL_2,
            BTN_EXIT: None  # None означает выход из FSM
        }
    },
    HALL_2: {
        "description": "В данном зале представлено искусство Средневековья: рыцарские доспехи и гобелены.",
        "navigation_text": "Доступные направления:\n• Зал 3 — Эпоха Возрождения",
        "transitions": {
            BTN_TO_H3: HALL_3
        }
    },
    HALL_3: {
        "description": "В данном зале представлено искусство Эпохи Возрождения: картины великих мастеров.",
        "navigation_text": "Доступные направления:\n• Зал 1 — Вернуться в главное фойе\n• Зал 4 — Современное искусство",
        "transitions": {
            BTN_TO_H1: HALL_1,
            BTN_TO_H4: HALL_4
        }
    },
    HALL_4: {
        "description": "В данном зале представлено Современное искусство и абстрактные инсталляции.",
        "navigation_text": "Доступные направления:\n• Зал 1 — Вернуться в главное фойе",
        "transitions": {
            BTN_TO_H1: HALL_1
        }
    }
}


def get_keyboard(buttons: list[str]) -> ReplyKeyboardMarkup:
    # Создает клавиатуру на основе списка названий кнопок.
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    for btn in buttons:
        markup.add(KeyboardButton(btn))
    return markup


def enter_room(chat_id: int, room_id: str) -> None:
    # Функция для перевода пользователя в указанный зал и отправки описания.
    user_states[chat_id] = room_id
    room_data = MUSEUM_DATA[room_id]

    message_text = f"{room_data['description']}\n\n{room_data['navigation_text']}"

    available_buttons = list(room_data['transitions'].keys())

    bot.send_message(
        chat_id,
        message_text,
        reply_markup=get_keyboard(available_buttons)
    )


@bot.message_handler(commands=['start'])
def cmd_start(message: Message) -> None:
    # Обработка входа в музей.
    chat_id = message.chat.id

    welcome_text = "Добро пожаловать! Пожалуйста, сдайте верхнюю одежду в гардероб!"
    bot.send_message(chat_id, welcome_text)

    enter_room(chat_id, HALL_1)


@bot.message_handler(content_types=['text'])
def handle_movement(message: Message) -> None:
    # Обработка перемещений между залами.
    chat_id = message.chat.id
    user_input = message.text

    current_room = user_states.get(chat_id)

    if not current_room:
        bot.send_message(
            chat_id,
            "Вы находитесь на улице. Чтобы войти в музей, отправьте команду /start",
            reply_markup=ReplyKeyboardRemove()
        )
        return

    room_data = MUSEUM_DATA[current_room]

    if user_input in room_data['transitions']:
        next_room = room_data['transitions'][user_input]

        if next_room is None:
            # Пользователь выбрал Выход
            exit_text = "Всего доброго, не забудьте забрать верхнюю одежду в гардеробе!"
            bot.send_message(chat_id, exit_text, reply_markup=ReplyKeyboardRemove())
            # Удаляем пользователя из состояний
            user_states.pop(chat_id, None)
        else:
            # Переводим в следующий зал
            enter_room(chat_id, next_room)
    else:
        # Если ввели текст, не соответствующий кнопкам текущего зала
        bot.send_message(
            chat_id,
            "Пожалуйста, используйте кнопки на клавиатуре для перемещения по музею."
        )


def main():
    bot.polling(none_stop=True)


main()
