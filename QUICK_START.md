# 🚀 БЫСТРЫЙ СТАРТ PRIATCH API

## ⚡ Один клик для запуска

### Windows PowerShell:
```powershell
.\restart_server.ps1
```

### Или вручную:

1. **Остановите сервер** (если запущен): Нажмите `Ctrl+C`

2. **Очистите кеш**:
   ```powershell
   Get-ChildItem -Path . -Filter "__pycache__" -Recurse -Directory | Remove-Item -Recurse -Force
   ```

3. **Запустите сервер**:
   ```bash
   python main.py
   ```

4. **Проверьте работу**:
   - Откройте http://localhost:8000/docs
   - Откройте http://localhost:8000/api/routes
   - Откройте http://localhost:8000/api/v1/test (должен вернуть `{"message": "API работает!", "status": "ok"}`)

## ✅ После запуска вы должны увидеть:

```
[PRE-START] Проверка роутов: найдено 10 API роутов
[PRE-START] Важные роуты:
  ['GET'] /api/v1/test
  ['POST'] /api/v1/profile/{user_id}
  ['GET'] /api/v1/preferences/{user_id}
  ['POST'] /api/v1/preferences/{user_id}
```

## 🔧 Если не работает:

1. Убедитесь, что сервер полностью остановлен (нет процессов Python)
2. Удалите файл `primatch.db` и запустите `python reset_db.py`
3. Запустите `python main.py` заново

## 📋 Основные эндпоинты:

- `POST /api/v1/profile/{user_id}` - Создать профиль
- `GET /api/v1/preferences/{user_id}` - Получить предпочтения
- `POST /api/v1/preferences/{user_id}` - Сохранить предпочтения
- `GET /api/v1/suggestions/{user_id}` - Получить предложения
- `POST /api/v1/swipe/{user_id}` - Свайп (лайк/пасс)
- `GET /api/v1/matches/{user_id}` - Получить мэтчи


