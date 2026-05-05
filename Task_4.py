import asyncio


async def apply_fertilizers(plant: str) -> None:
    print(f"7 Application of fertilizers for {plant}")
    await asyncio.sleep(3 / 1000)
    print(f"7 Fertilizers for the {plant} have been introduced")


async def treat_pests(plant: str) -> None:
    print(f"8 Treatment of {plant} from pests")
    await asyncio.sleep(5 / 1000)
    print(f"8 The {plant} is treated from pests")


async def main_growing_sequence(
        plant: str, soak_time: int, sprout_time: int, root_time: int
) -> None:
    print(f"0 Beginning of sowing the {plant} plant")
    print(f"1 Soaking of the {plant} started")
    await asyncio.sleep(soak_time / 1000)

    print(f"2 Soaking of the {plant} is finished")
    print(f"3 Shelter of the {plant} is supplied")
    await asyncio.sleep(sprout_time / 1000)

    print(f"4 Shelter of the {plant} is removed")
    print(f"5 The {plant} has been transplanted")
    await asyncio.sleep(root_time / 1000)

    print(f"6 The {plant} has taken root")


async def process_plant(
        plant: str, soak_time: int, sprout_time: int, root_time: int
) -> None:
    # Запускаем 3 процесса для данного растения конкурентно
    await asyncio.gather(
        main_growing_sequence(plant, soak_time, sprout_time, root_time),
        apply_fertilizers(plant),
        treat_pests(plant)
    )

    print(f"9 The seedlings of the {plant} are ready")


async def sowing(*plants: tuple) -> None:
    tasks = [
        process_plant(plant, soak_time, sprout_time, root_time)
        for plant, soak_time, sprout_time, root_time in plants
    ]

    # Ждем завершения работы со всеми растениями
    await asyncio.gather(*tasks)


def main():
    data = [
        ('carrot', 7, 18, 2),
        ('cabbage', 2, 6, 10),
        ('onion', 5, 12, 7)
    ]

    asyncio.run(sowing(*data))


main()
