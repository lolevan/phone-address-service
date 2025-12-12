# Phone ↔ Address Microservice (FastAPI + Redis, async, Docker)

Микросервис хранит связки **телефон → адрес** в Redis и предоставляет REST API.

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

- Swagger: `http://localhost:8000/docs`
- Base URL: `http://localhost:8000/api/v1`

## Эндпоинты

### 1) Получить адрес по телефону
`GET /api/v1/phone-address/{phone}`

- `200` → `{ "phone": "...", "address": "..." }`
- `404` → если телефона нет

### 2) Создать связку
`POST /api/v1/phone-address`

Body:
```json
{ "phone": "+79991234567", "address": "Moscow, Tverskaya 1" }
```

- `201` → создано
- `409` → если телефон уже существует

### 3) Обновить адрес
`PUT /api/v1/phone-address/{phone}`

Body:
```json
{ "address": "New address" }
```

- `200` → обновлено
- `404` → если телефона нет

### 4) Удалить связку
`DELETE /api/v1/phone-address/{phone}`

- `204` → удалено
- `404` → если телефона нет

## Архитектура (слои)

- `api/` — HTTP слой (роуты, зависимости)
- `services/` — бизнес-логика (use-cases)
- `repositories/` — доступ к данным (Redis)
- `schemas/` — DTO (Pydantic)
- `core/` — настройки/ошибки/логирование
- `db/` — инициализация Redis клиента

Репозиторий прячет детали Redis, сервис отделяет бизнес-правила от транспорта SOLID и чистый код.
