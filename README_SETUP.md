# Инструкция по запуску PriMatch API

## Быстрый старт

### 1. Убедитесь, что все зависимости установлены

```bash
pip install -r requirements.txt
```

### 2. Пересоздайте базу данных (если нужно)

```bash
python reset_db.py
```

### 3. Запустите сервер

**ВАЖНО**: Остановите все предыдущие экземпляры сервера перед запуском!

```bash
python main.py
```

Сервер запустится на `http://localhost:8000`

### 4. Проверьте работу API

- Документация API: http://localhost:8000/docs
- Список всех роутов: http://localhost:8000/api/routes
- Health check: http://localhost:8000/health

## Решение проблем с 404 ошибками

Если вы получаете ошибки 404:

1. **Полностью остановите сервер** (Ctrl+C в терминале)
2. **Перезапустите сервер**: `python main.py`
3. **Проверьте, что роуты зарегистрированы**: откройте http://localhost:8000/api/routes

## Проверка эндпоинтов

Запустите тестовый скрипт:

```bash
python test_endpoints.py
```

## Структура API роутов

Все API роуты доступны по адресу `/api/v1/...`:

- `POST /api/v1/register` - Регистрация пользователя
- `POST /api/v1/profile/{user_id}` - Создание профиля
- `GET /api/v1/preferences/{user_id}` - Получить предпочтения
- `POST /api/v1/preferences/{user_id}` - Сохранить предпочтения
- `GET /api/v1/suggestions/{user_id}` - Получить предложения
- `POST /api/v1/swipe/{user_id}` - Свайп (лайк/пасс)
- `GET /api/v1/matches/{user_id}` - Получить мэтчи
- `POST /api/v1/report/{user_id}` - Пожаловаться на пользователя
- `POST /api/v1/mock-users` - Создать тестовых пользователей


