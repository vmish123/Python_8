import telebot
import requests
from telebot.types import Message

BOT_TOKEN = '8785753668:AAG8TKVrGnwPzKA0pLjE1pLTnG21wFC89d4'
YANDEX_GEO_KEY = '6fbfb3e4-1f3a-4421-9d32-58d02b4edacf'

bot = telebot.TeleBot(BOT_TOKEN)


def get_coordinates_and_address(query: str) -> dict:
    url = "http://geocode-maps.yandex.ru/1.x/"
    params = {
        "apikey": YANDEX_GEO_KEY,
        "geocode": query,
        "format": "json"
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()

        data = response.json()
        features = data["response"]["GeoObjectCollection"]["featureMember"]

        # Обработка ситуации "ничего не найдено"
        if not features:
            return {"status": "not_found"}

        # Берем первый найденный объект
        geo_object = features[0]["GeoObject"]

        # Координаты возвращаются в формате "долгота широта"
        lon, lat = geo_object["Point"]["pos"].split()

        # Получаем полный адрес объекта
        full_address = geo_object["metaDataProperty"]["GeocoderMetaData"]["text"]

        return {
            "status": "ok",
            "lon": lon,
            "lat": lat,
            "address": full_address
        }

    except requests.exceptions.HTTPError as e:
        return {"status": "http_error", "message": f"HTTP Ошибка сервера: {e.response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"status": "connection_error", "message": f"Ошибка соединения: {str(e)}"}


def get_map_image(lon: str, lat: str) -> bytes | None:
    url = "https://static-maps.yandex.ru/1.x/"

    params = {
        "ll": f"{lon},{lat}",
        "z": "15",
        "l": "map",
        "pt": f"{lon},{lat},pm2rdm"
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException:
        return None


@bot.message_handler(commands=['start'])
def cmd_start(message: Message) -> None:
    bot.send_message(
        message.chat.id,
        "Напишите любой адрес или название места "
    )


@bot.message_handler(content_types=['text'])
def handle_location_query(message: Message) -> None:
    # Обрабатывает текстовый запрос пользователя и отправляет карту.
    chat_id = message.chat.id
    query = message.text

    bot.send_chat_action(chat_id, 'upload_photo')
    geo_data = get_coordinates_and_address(query)

    if geo_data["status"] == "not_found":
        bot.send_message(chat_id, f"По запросу «{query}» ничего не найдено. Попробуйте уточнить адрес.")
        return
    elif geo_data["status"] in ["http_error", "connection_error"]:
        bot.send_message(chat_id, f"Произошла ошибка при поиске.\nДиагностика: {geo_data['message']}")
        return

    # Извлекаем полученные данные
    lon = geo_data["lon"]
    lat = geo_data["lat"]
    address = geo_data["address"]

    # Получаем картинку карты
    map_image = get_map_image(lon, lat)

    # Отправляем картинку с аннотацией одним сообщением
    caption_text = f"Найдено: {address}\nКоординаты: {lat}, {lon}"

    bot.send_photo(
        chat_id,
        photo=map_image,
        caption=caption_text,
        parse_mode='HTML'
    )


def main():
    bot.polling(none_stop=True)


main()
