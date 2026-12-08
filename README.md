# partition-orientation-async

Дополнительное задание лабораторной 8: асинхронный сервис поворота 3D-модели перегородки и короткий опрос ленты.

Основной веб-сервис на NestJS, поэтому этот сервис на FastAPI и asyncio (в методичке для NestJS указан Asyncio).

- Бэкенд, ветка `partition-model-orientation`: https://github.com/sonechka-goryacheva/partition-insulation-backend
- Фронтенд, ветка `partition-feed-model`: https://github.com/sonechka-goryacheva/partition-insulation-frontend
- GitHub Pages: https://sonechka-goryacheva.github.io/partition-insulation-frontend/

## Чем методы отличаются от примера методички

В README-7 пример про обмен валют: `POST /api/exchange_async` и `PUT /api/exchange_result`. В README-8 короткий опрос ходит на чужой `https://api.chucknorris.io/jokes/random`.

По теме перегородок эти адреса не подходят. Используются свои методы с полями конструкции:

| В методичке | В этой работе | Зачем |
|---|---|---|
| `POST /api/exchange_async` | `POST /api/partition-orientation` | запуск отложенного поворота |
| `PUT /api/exchange_result` | `PUT /api/partitions/{id}/orientation` | запись новых углов в основной сервис |
| `fetch('https://api.chucknorris.io/jokes/random')` каждые 2 с | `GET /api/partitions/feed/{id}` каждые 2 с | short polling той же конструкции |
| `token` / `MY_SECRET_TOKEN` | `partitionAsyncToken` = `soundrw8` | псевдоавторизация, 8 символов |
| `request_id`, `exchange_rate`, `bills` | `partitionSystemId`, `partitionYawDeg`, `partitionPitchDeg`, `partitionThicknessMm`, `soundIndexRw` | поля услуги, а не купюр |

Лента с `?next=true` сразу отдаёт конструкцию и не ждёт расчёт. Этот сервис 5–10 секунд считает новое положение и сам вызывает `PUT` основного сервиса. В базу FastAPI не ходит.

## Short polling на фронтенде

Как в методичке ЛР-8: `setTimeout` на 2 секунды и сброс таймера в cleanup `useEffect`. Вызывается не шутка, а метод ленты по id без `next`, чтобы поворот не запускался снова:

```javascript
useEffect(() => {
  if (pageData === null) return;
  const timer = setTimeout(() => {
    dispatch(getPartitionFeedItem({
      partitionSystemId: pageData.partitionSystemId,
    }));
  }, 2000);
  return () => clearTimeout(timer);
});
```

Адрес показа: `https://10.74.243.138:3000/partition-insulation-frontend/partition-feed?next=true`. После первого ответа адрес меняется на `/partition-feed/{id}`.

## Методы

### 1. Запуск расчёта — этот сервис

`POST http://localhost:8000/api/partition-orientation`

Тело:

```json
{
  "partitionSystemId": 1,
  "partitionYawDeg": 40,
  "partitionPitchDeg": 5,
  "partitionThicknessMm": 120,
  "soundIndexRw": 52,
  "partitionAsyncToken": "soundrw8"
}
```

Ответ сразу `{"status":"ok"}`. Неверный или пустой набор полей — 400.

### 2. Запись углов — основной сервис (NestJS)

`PUT http://localhost:8080/api/partitions/{id}/orientation`

```json
{
  "partitionAsyncToken": "soundrw8",
  "partitionYawDeg": 92,
  "partitionPitchDeg": -3
}
```

Сессия пользователя не нужна. Другой ключ — 401, углы не меняются.

### 3. Лента — запуск и проверка

- `GET /api/partitions/feed/{id}?next=true` — конструкция сразу, плюс вызов пункта 1.
- `GET /api/partitions/feed/{id}` — те же поля, через 5–10 с уже новые `partitionYawDeg` и `partitionPitchDeg`.

Формулы от предыдущего положения:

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

`.env`: `MAIN_SERVICE_URL=http://localhost:8080`, `PARTITION_ASYNC_TOKEN=soundrw8`.
