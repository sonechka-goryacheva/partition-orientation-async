import asyncio
import random


async def turn_partition_model(
    partition_yaw_deg: int,
    partition_pitch_deg: int,
    partition_thickness_mm: int,
    sound_index_rw: int,
) -> tuple[int, int]:
    # Имитация долгого расчёта: ответ HTTP уже отдан, здесь ждём 5–10 секунд.
    await asyncio.sleep(random.uniform(5, 10))
    # Новое положение зависит от предыдущего и от параметров перегородки.
    yaw = (partition_yaw_deg + sound_index_rw) % 360
    pitch = partition_pitch_deg + round(partition_thickness_mm / 50) - 10
    pitch = max(-45, min(45, pitch))
    print(
        f"Поворот модели: рыскание {yaw}°, наклон {pitch}° "
        f"(было {partition_yaw_deg}° / {partition_pitch_deg}°)"
    )
    return yaw, pitch
