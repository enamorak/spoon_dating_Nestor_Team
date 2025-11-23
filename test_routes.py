"""
Тестовый скрипт для проверки доступности роутов
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_routes():
    """Проверяет доступность основных роутов"""
    routes_to_test = [
        ("GET", "/api/v1/preferences/1"),
        ("POST", "/api/v1/preferences/1"),
        ("POST", "/api/v1/profile/1"),
        ("GET", "/api/v1/suggestions/1"),
    ]
    
    print("Тестирование роутов...")
    print("=" * 50)
    
    for method, path in routes_to_test:
        url = f"{BASE_URL}{path}"
        try:
            if method == "GET":
                response = requests.get(url, timeout=5)
            elif method == "POST":
                # Отправляем минимальный JSON для POST запросов
                response = requests.post(
                    url,
                    json={"min_age": 20, "max_age": 30} if "preferences" in path else {"name": "Test", "age": 25},
                    timeout=5
                )
            
            status = response.status_code
            if status == 404:
                print(f"❌ {method} {path} - 404 Not Found")
            elif status == 400 or status == 500:
                # 400/500 означает, что роут найден, но есть проблема с данными
                print(f"✓ {method} {path} - {status} (роут найден, но ошибка в данных)")
            else:
                print(f"✓ {method} {path} - {status}")
        except requests.exceptions.ConnectionError:
            print(f"❌ {method} {path} - Сервер не запущен!")
        except Exception as e:
            print(f"❌ {method} {path} - Ошибка: {str(e)}")
    
    print("=" * 50)

if __name__ == "__main__":
    test_routes()


