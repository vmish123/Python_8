import asyncio
import aiohttp

# Список сервисов с настройками парсинга ответа
SERVICES = [
    {
        "name": "api.ipify.org",
        "url": "https://api.ipify.org/",
        "is_json": False
    },
    {
        "name": "ip-api.com",
        "url": "http://ip-api.com/json/",
        "is_json": True,
        "json_key": "query"
    },
    {
        "name": "ifconfig.me",
        "url": "https://ifconfig.me/ip",
        "is_json": False
    }
]


async def fetch_ip(session: aiohttp.ClientSession, service: dict) -> tuple:
    # Асинхронно запрашивает IP-адрес у указанного сервиса.
    # Возвращает кортеж (имя_сервиса, ip_адрес).

    url = service["url"]
    name = service["name"]

    async with session.get(url, timeout=5) as response:

        # Разбираем ответ в зависимости от формата, который возвращает сервис
        if service.get("is_json"):
            data = await response.json()
            return name, data[service["json_key"]]

        else:
            text = await response.text()
            return name, text.strip()


async def get_first_successful_ip() -> tuple:
    # Запускает запросы ко всем сервисам конкурентно,
    # и возвращает результат первого успешного.

    async with aiohttp.ClientSession() as session:
        tasks = {
            asyncio.create_task(fetch_ip(session, service))
            for service in SERVICES
        }

        while tasks:
            done, pending = await asyncio.wait(
                tasks, return_when=asyncio.FIRST_COMPLETED
            )

            for task in done:
                try:
                    result = task.result()

                    for p_task in pending:
                        p_task.cancel()

                    return result

                except Exception:
                    pass

            tasks = pending


def main():
    # Запуск главного асинхронного цикла
    name, ip = asyncio.run(get_first_successful_ip())

    if ip:
        print(f"Ваш IP: {ip}")
        print(f"Ответивший сервис: {name}")


asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
main()
