import asyncio
import time


async def process_candidate(
        name: str,
        prep_time_1: float,
        def_time_1: float,
        prep_time_2: float,
        def_time_2: float
) -> None:

    speed_factor = 100
    rest_time = 5

    # Первое задание
    print(f"{name} started the 1 task.")
    await asyncio.sleep(prep_time_1 / speed_factor)

    print(f"{name} moved on to the defense of the 1 task.")
    await asyncio.sleep(def_time_1 / speed_factor)

    print(f"{name} completed the 1 task.")

    # Отдых
    print(f"{name} is resting.")
    await asyncio.sleep(rest_time / speed_factor)

    # Второе задание
    print(f"{name} started the 2 task.")
    await asyncio.sleep(prep_time_2 / speed_factor)

    print(f"{name} moved on to the defense of the 2 task.")
    await asyncio.sleep(def_time_2 / speed_factor)

    print(f"{name} completed the 2 task.")


async def interviews(*candidates: tuple) -> None:
    # Принимает произвольное число претендентов и
    # запускает процесс собеседования конкурентно.
    tasks = [process_candidate(*candidate) for candidate in candidates]
    await asyncio.gather(*tasks)


def main():
    data = [
        ('Ivan', 5, 2, 7, 2),
        ('John', 3, 4, 5, 1),
        ('Sophia', 4, 2, 5, 1)
    ]

    t0 = time.time()

    asyncio.run(interviews(*data))

    print(time.time() - t0)


main()
