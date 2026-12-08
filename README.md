# partition-orientation-async

Дополнительное задание лабораторной 8: асинхронный сервис поворота 3D-модели перегородки.

Основной веб-сервис на NestJS, поэтому этот сервис на FastAPI и asyncio (в методичке для NestJS указан Asyncio).

- Бэкенд, ветка `partition-model-orientation`: https://github.com/sonechka-goryacheva/partition-insulation-backend
- Фронтенд, ветка `partition-feed-model`: https://github.com/sonechka-goryacheva/partition-insulation-frontend
- GitHub Pages: https://sonechka-goryacheva.github.io/partition-insulation-frontend/

### Дополнительные задания ДЗ / Лабораторная 8

> Внести каждое в Задачи и Заключение. ОБНОВИТЬ ДИАГРАММЫ

#### Межсервисное взаимодействие (+3 балла)

- **Цель работы**: Межсервисное взаимодействие, асинхронность, внедрение Real-time web
- **Порядок показа**: **Скриншоты 1-2** Открыть страницу ленты с `?next=true`, 5-10 секунд показать, что положение поменялось. **Скриншоты 3-4** Вызвать через `insomnia` GET ленты с `?next=true`, через 5-10 секунд снова этот метод по `id услуги` с новыми углами 3D модели. **Скриншоты 5-8** Затем вызвать http-метод асинхронного сервиса, показать что по `id услуги` появился результат с задержкой, потом вызвать новый метод основного сервиса с ключом, чтобы изменить результат, показать по `id услуги` новые углы.
- **Контрольные вопросы**: grpc, асинхронность, веб-сервис
- **Задание**: Создание асинхронного сервиса для отложенного действия (изменение положения 3D модели), визуализация с помощью `Three.js`, `Short Polling`

На странице `Ленты` заменить видео на просмотр 3D модели с помощью `Three.js`, на странице Добавления добавлять не видео, а 3D модель. Для отображения изменений во фронтенде использовать `Short Polling` в котором вызывать метод лента по `id услуги`. Доработать развертывания, ER, сделать вторую диаграмму последовательности по процессу асинхронного сервиса.

Добавить асинхронный сервис на другом языке (кто делал на NestJS нужно на Asyncio, кто на Golang - на NestJS, кто на FastAPI - на Rust), который запускается при открытии страницы `Лента` (только с `?next=true`), по истечении таймера он обновляет положение модели в БД. Требуется разработать второй простой асинхронный сервис с одним http-методом для выполнения отложенного действия в вашей системе изменения положения 3D модели. Действие выполняется с задержкой 5–10 секунд, результат сервиса вычисляется по формулам с учетом предыдущего положения. В таблице `услуг` добавить 2 угла поворота модели. При создании `услуги` эти поля инициализировать случайно.

В исходном веб-сервисе также необходимо добавить http-метод для внесения результатов. Асинхронный сервис взаимодействует с основным через `http`, без прямого обращения в БД. Добавить псевдо авторизацию в методе основного сервиса - передавать как константу какой-нибудь ключ-токен, например на 8 байт, и через if просто проверять на совпадение это поле.

* [Методические указания NestJS](https://github.com/iu5git/Web/blob/main/tutorials/async-nest/README.md)
* [Методические указания Rust](https://github.com/iu5git/Web/blob/main/tutorials/async-rust/README.md)
* [Методические указания Asyncio](https://github.com/iu5git/Web/blob/main/tutorials/asyncio/README.md)
* [Short Polling](https://github.com/iu5git/Web/blob/main/tutorials/short-polling/README.md)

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
