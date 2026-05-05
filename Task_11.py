import telebot
from telebot.types import Message, ReplyKeyboardMarkup, KeyboardButton
from deep_translator import GoogleTranslator

BOT_TOKEN = '8785753668:AAG8TKVrGnwPzKA0pLjE1pLTnG21wFC89d4'
bot = telebot.TeleBot(BOT_TOKEN)

BTN_RU_EN = "С русского на английский"
BTN_EN_RU = "С английского на русский"

# Словарь для хранения направлений перевода конкретных пользователей.
user_directions: dict[int, str] = {}


def get_keyboard() -> ReplyKeyboardMarkup:
    # Создает и возвращает клавиатуру выбора языка.
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton(BTN_RU_EN))
    markup.add(KeyboardButton(BTN_EN_RU))
    return markup


@bot.message_handler(commands=['start'])
def cmd_start(message: Message) -> None:
    # Обработка команды /start.
    chat_id = message.chat.id

    # Устанавливаем направление по умолчанию для нового пользователя
    user_directions[chat_id] = 'ru-en'

    bot.send_message(
        chat_id,
        "Выберите направление перевода на клавиатуре ниже и просто отправьте текст.",
        reply_markup=get_keyboard()
    )


@bot.message_handler(content_types=['text'])
def handle_text(message: Message) -> None:
    # Обрабатывает входящий текст: кнопки настроек или текст для перевода.
    chat_id = message.chat.id
    text = message.text

    if text == BTN_RU_EN:
        user_directions[chat_id] = 'ru-en'
        bot.send_message(chat_id, "Направление изменено: Русский ➔ Английский")
        return

    elif text == BTN_EN_RU:
        user_directions[chat_id] = 'en-ru'
        bot.send_message(chat_id, "Направление изменено: Английский ➔ Русский")
        return

    # Получаем текущее направление пользователя (по умолчанию 'ru-en', если его нет в словаре)
    current_direction = user_directions.get(chat_id, 'ru-en')

    # Определяем языки источника и результата в зависимости от состояния
    if current_direction == 'ru-en':
        source_lang = 'ru'
        target_lang = 'en'
    else:
        source_lang = 'en'
        target_lang = 'ru'

    bot.send_chat_action(chat_id, 'typing')

    try:
        # Выполняем перевод
        translated_text = GoogleTranslator(source=source_lang, target=target_lang).translate(text)

        # Отправляем результат
        bot.send_message(chat_id, f"Перевод: \n{translated_text}", parse_mode='HTML')

    except Exception as e:
        # Обработка возможных ошибок
        bot.send_message(chat_id, "Произошла ошибка при переводе.")
        print(f"Ошибка перевода: {e}")


def main():
    user_directions.clear()
    bot.polling(none_stop=True)


main()
