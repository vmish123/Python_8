import telebot
from telebot.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
import json
import random

BOT_TOKEN = '8785753668:AAG8TKVrGnwPzKA0pLjE1pLTnG21wFC89d4'
JSON_FILE_PATH = 'questions.json'
QUESTIONS_PER_TEST = 10

bot = telebot.TeleBot(BOT_TOKEN)

# Словарь для хранения прогресса пользователей
user_sessions = {}


def load_questions() -> list[dict]:
    # Загружает и возвращает список вопросов из JSON файла.
    with open(JSON_FILE_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
        return data.get("test", [])


def get_start_keyboard() -> ReplyKeyboardMarkup:
    # Клавиатура для старта теста.
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("Начать тест"))
    return markup


@bot.message_handler(commands=['start'])
def cmd_start(message: Message) -> None:
    # Обработчик команды /start.
    bot.send_message(
        message.chat.id,
        "Команда /stop прервет тест",
        reply_markup=get_start_keyboard()
    )


@bot.message_handler(commands=['stop'])
def cmd_stop(message: Message) -> None:
    # Обработчик команды /stop.
    chat_id = message.chat.id

    # Удаляем сессию пользователя, если она была
    if chat_id in user_sessions:
        del user_sessions[chat_id]

    bot.send_message(
        chat_id,
        "Тест прерван. Чтобы начать заново, отправьте /start",
        reply_markup=ReplyKeyboardRemove()
    )


@bot.message_handler(func=lambda message: message.text == "Начать тест")
def start_quiz(message: Message) -> None:
    # Инициализация сессии тестирования для пользователя.
    chat_id = message.chat.id
    all_questions = load_questions()

    # Выбираем 10 случайных вопросов
    selected_questions = random.sample(all_questions, k=10)

    # Инициализируем прогресс пользователя
    user_sessions[chat_id] = {
        'score': 0,
        'questions': selected_questions,
        'current_index': 0
    }

    # Убираем клавиатуру с кнопкой "Начать"
    bot.send_message(
        chat_id,
        f"Впереди 10 вопросов. Пиши ответы текстом.",
        reply_markup=ReplyKeyboardRemove()
    )

    # Задаем первый вопрос
    ask_question(chat_id)


def ask_question(chat_id: int) -> None:
    # Отправляет пользователю текущий вопрос.
    session = user_sessions.get(chat_id)
    if not session:
        return

    index = session['current_index']

    # Если вопросы закончились
    if index >= len(session['questions']):
        finish_quiz(chat_id)
        return

    # Получаем текущий вопрос
    current_q = session['questions'][index]
    question_text = f"Вопрос {index + 1}/{len(session['questions'])}:\n\n{current_q['question']}"

    # Отправляем сообщение и ждем ответа
    msg = bot.send_message(chat_id, question_text)

    # Перенаправляем следующее сообщение пользователя в функцию check_answer
    bot.register_next_step_handler(msg, check_answer)


def check_answer(message: Message) -> None:
    # Проверяет ответ пользователя и переводит к следующему вопросу.
    chat_id = message.chat.id
    user_text = message.text

    # Если пользователь ввел команду во время теста
    if user_text in ['/stop', '/start']:
        bot.clear_step_handler_by_chat_id(chat_id)  # Очищаем ожидание ответа
        if user_text == '/stop':
            cmd_stop(message)
        else:
            cmd_start(message)
        return

    session = user_sessions.get(chat_id)
    if not session:
        return

    index = session['current_index']
    correct_answer = session['questions'][index]['response']

    # Проверка ответа
    if user_text.strip().lower() == correct_answer.strip().lower():
        session['score'] += 1
        bot.send_message(chat_id, "Верно!")
    else:
        bot.send_message(chat_id, f"Неверно. Правильный ответ: {correct_answer}")

    session['current_index'] += 1

    # Задаем следующий вопрос
    ask_question(chat_id)


def finish_quiz(chat_id: int) -> None:
    # Выводит результаты и предлагает начать заново.
    session = user_sessions.get(chat_id)
    if not session:
        return

    score = session['score']
    total = len(session['questions'])

    # Очищаем сессию
    del user_sessions[chat_id]

    bot.send_message(
        chat_id,
        f"Тест завершен!\nВаш результат: {score} из {total} правильных ответов.",
        reply_markup=get_start_keyboard()
    )


def main():
    user_sessions.clear()
    bot.polling(none_stop=True)


main()
