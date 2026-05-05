import asyncio


async def factorial(name, number):
    f = 1
    for i in range(2, number + 1):
        print(f"Task {name}: Compute factorial({i})...")
        await asyncio.sleep(0.1)
        f *= i
    print(f"Task {name}: factorial({number}) = {f}")


async def main():
    # Запускаем задачи конкурентно с помощью asyncio.gather
    await asyncio.gather(
        factorial("A", 15),
        factorial("B", 7),
        factorial("C", 4)
    )

asyncio.run(main())

# Задачи выполняются в следующем порядке: С -> B -> A
