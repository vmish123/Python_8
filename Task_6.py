import telebot
from datetime import datetime

BOT_TOKEN = '8785753668:AAG8TKVrGnwPzKA0pLjE1pLTnG21wFC89d4'
bot = telebot.TeleBot(BOT_TOKEN)


@bot.message_handler(commands=['time'])
def send_time(message: telebot.types.Message) -> None:
    # Обработчик команды /time.
    current_time = datetime.now().strftime("%H:%M:%S")

    bot.send_message(message.chat.id, f"Текущее время: {current_time}")


@bot.message_handler(commands=['date'])
def send_date(message: telebot.types.Message) -> None:
    # Обработчик команды /date.
    current_date = datetime.now().strftime("%d.%m.%Y")

    bot.send_message(message.chat.id, f"Текущая дата: {current_date}")


def main():
    bot.polling(none_stop=True)


main()
