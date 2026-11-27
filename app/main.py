from fastapi import FastAPI

from app.api.endpoints import router

app = FastAPI(title="Partition orientation service")
app.include_router(router)


@app.get("/")
async def root():
    return {"message": "Сервис поворота модели перегородки запущен"}
