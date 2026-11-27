import httpx

from app.config import settings
from app.services.orientation import turn_partition_model


async def send_partition_orientation(
    partition_system_id: int,
    partition_yaw_deg: int,
    partition_pitch_deg: int,
    partition_thickness_mm: int,
    sound_index_rw: int,
    partition_async_token: str,
) -> None:
    if partition_async_token != settings.PARTITION_ASYNC_TOKEN:
        print("Ключ не совпал, результат в основной сервис не отправляю")
        return

    yaw, pitch = await turn_partition_model(
        partition_yaw_deg,
        partition_pitch_deg,
        partition_thickness_mm,
        sound_index_rw,
    )

    async with httpx.AsyncClient() as client:
        response = await client.put(
            settings.orientation_url(partition_system_id),
            json={
                "partitionAsyncToken": settings.PARTITION_ASYNC_TOKEN,
                "partitionYawDeg": yaw,
                "partitionPitchDeg": pitch,
            },
        )
        response.raise_for_status()
