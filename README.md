# partition-orientation-async

Асинхронный сервис поворота 3D-модели перегородки. Основной веб-сервис на NestJS, поэтому этот сервис на FastAPI и asyncio.

Лента с `?next=true` сразу получает конструкцию. Этот сервис 5–10 секунд считает новое положение и отправляет его `PUT`-запросом в основной сервис. В базу сам не ходит. Ключ `soundrw8` передаётся в теле запроса.

Новые углы считаются от предыдущих и от параметров конструкции:

- рыскание = (текущее рыскание + Rw) mod 360
- наклон ограничен от −45° до 45°: текущий наклон + округление(толщина в мм / 50) − 10

## Запуск

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

`POST /api/partition-orientation` сразу отвечает `{"status":"ok"}`. Через 5–10 секунд выполняется `PUT http://localhost:8080/api/partitions/{id}/orientation`.
