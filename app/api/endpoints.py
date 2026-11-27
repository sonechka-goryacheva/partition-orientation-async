from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.core.background import send_partition_orientation

router = APIRouter(prefix="/api", tags=["partition-orientation"])


@router.post("/partition-orientation")
async def submit_partition_orientation(data: dict, background_tasks: BackgroundTasks):
    required = (
        "partitionSystemId",
        "partitionYawDeg",
        "partitionPitchDeg",
        "partitionThicknessMm",
        "soundIndexRw",
        "partitionAsyncToken",
    )
    if any(data.get(field) is None for field in required):
        raise HTTPException(status_code=400, detail="Invalid payload")

    # Задача уходит в фон, клиент получает ответ сразу.
    background_tasks.add_task(
        send_partition_orientation,
        partition_system_id=int(data["partitionSystemId"]),
        partition_yaw_deg=int(data["partitionYawDeg"]),
        partition_pitch_deg=int(data["partitionPitchDeg"]),
        partition_thickness_mm=int(data["partitionThicknessMm"]),
        sound_index_rw=int(data["soundIndexRw"]),
        partition_async_token=str(data["partitionAsyncToken"]),
    )
    return {"status": "ok"}
