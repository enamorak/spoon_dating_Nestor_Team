"""
PriMatch API - Дейтинг-сервис с Zero-Trust архитектурой
Главный файл приложения FastAPI - РАБОЧАЯ ВЕРСИЯ
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.models.database import create_db_and_tables

# Импортируем роутер
from app.api.v1.user_routes import router as user_router

# Создаем приложение FastAPI
app = FastAPI(
    title="PriMatch API",
    description="Дейтинг-сервис с Zero-Trust Data Storage архитектурой",
    version="1.0.0"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутер СРАЗУ после middleware
app.include_router(user_router, prefix="/api", tags=["users"])

@app.on_event("startup")
async def startup_event():
    """Создает таблицы в БД при запуске"""
    create_db_and_tables()
    api_routes = [r for r in app.routes if hasattr(r, 'path') and '/api/v1' in r.path]
    print(f"\n[STARTUP] Зарегистрировано API роутов: {len(api_routes)}")
    for route in api_routes[:5]:
        methods = list(route.methods) if hasattr(route, 'methods') else []
        print(f"[STARTUP]   {methods} {route.path}")

@app.get("/")
def root():
    return {"message": "PriMatch API", "docs": "/docs", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/api/routes")
def list_routes():
    """Список всех роутов"""
    routes = []
    for route in app.routes:
        if hasattr(route, "path") and hasattr(route, "methods"):
            routes.append({"path": route.path, "methods": list(route.methods)})
    return {"routes": routes, "total": len(routes)}

if __name__ == "__main__":
    import uvicorn
    import sys
    
    # Финальная проверка перед запуском
    api_routes = [r for r in app.routes if hasattr(r, 'path') and '/api/v1' in r.path]
    print(f"\n[PRE-START] Проверка роутов: найдено {len(api_routes)} API роутов")
    
    if len(api_routes) == 0:
        print("[ERROR] API роуты не найдены! Проверьте импорт роутера.")
        sys.exit(1)
    
    # Показываем важные роуты
    important_routes = [r for r in api_routes if any(x in r.path for x in ['preferences', 'profile', 'test'])]
    if important_routes:
        print("[PRE-START] Важные роуты:")
        for route in important_routes:
            methods = list(route.methods) if hasattr(route, 'methods') else []
            print(f"  {methods} {route.path}")
    
    print("\n[START] Запуск сервера на http://0.0.0.0:8000")
    print("[INFO] Документация: http://localhost:8000/docs")
    print("[INFO] Проверка роутов: http://localhost:8000/api/routes\n")
    
    # Запуск без reload для максимальной стабильности
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
