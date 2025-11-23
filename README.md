# PriMatch - Дейтинг-сервис с Zero-Trust архитектурой

MVP-проект дейтинг-сервиса с архитектурой Zero-Trust Data Storage. Все PII (Personal Identifiable Information) шифруются и хешируются перед сохранением в SQLite.

## Стек технологий

- **Backend**: FastAPI + SQLite + SQLAlchemy
- **Frontend**: React + Vite + Tailwind CSS
- **Шифрование**: AES-256 (Fernet) + bcrypt

## Структура проекта

```
hack_nestor/
├── app/
│   ├── models/
│   │   ├── database.py          # Настройка БД
│   │   └── user_model.py        # Модели пользователей
│   ├── services/
│   │   ├── encryption_service.py    # Сервис шифрования
│   │   └── matching_engine.py       # Движок подбора
│   └── api/
│       └── v1/
│           └── user_routes.py       # API роуты
├── src/
│   ├── App.jsx                  # React приложение (все в одном файле)
│   ├── main.jsx
│   └── index.css
├── main.py                      # Точка входа FastAPI
├── requirements.txt             # Python зависимости
├── package.json                 # Node.js зависимости
└── README.md
```

## Установка и запуск

### Backend

1. Установите Python зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите FastAPI сервер:
```bash
python main.py
```

Сервер запустится на `http://localhost:8000`
API документация доступна на `http://localhost:8000/docs`

### Frontend

1. Установите Node.js зависимости:
```bash
npm install
```

2. Запустите React приложение:
```bash
npm run dev
```

Приложение откроется на `http://localhost:3000`

## Использование

1. **Создание тестовых пользователей**: На главной странице нажмите "Создать тестовых пользователей" для заполнения БД тестовыми данными.

2. **Создание профиля**: Нажмите "Создать профиль" и заполните форму (имя, возраст, биография, фото).

3. **Поиск совпадений**: Нажмите "Найти совпадения" для просмотра предложений. Используйте кнопки "Like" и "Pass" для свайпов.

## API Endpoints

- `POST /api/v1/register` - Регистрация пользователя
- `POST /api/v1/profile/{user_id}` - Создание/обновление профиля
- `GET /api/v1/suggestions/{user_id}` - Получение предложений для подбора
- `POST /api/v1/mock-users` - Создание тестовых пользователей

## Zero-Trust особенности

- Все PII данные (имя, биография, фото) шифруются перед сохранением
- Email хешируется для проверки уникальности
- Пароли хешируются с помощью bcrypt
- Возраст хешируется в диапазоны (5-летние интервалы) для подбора
- При подборе дешифруются только минимальные необходимые поля


