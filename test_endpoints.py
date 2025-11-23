"""
Тестовый скрипт для проверки всех эндпоинтов
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_endpoints():
    """Проверяет все эндпоинты API"""
    
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ ЭНДПОИНТОВ PRIATCH API")
    print("=" * 60)
    
    # Список эндпоинтов для проверки
    endpoints = [
        {
            "method": "GET",
            "url": f"{BASE_URL}/",
            "data": None,
            "description": "Главная страница"
        },
        {
            "method": "GET",
            "url": f"{BASE_URL}/health",
            "data": None,
            "description": "Health check"
        },
        {
            "method": "GET",
            "url": f"{BASE_URL}/api/v1/preferences/1",
            "data": None,
            "description": "GET preferences (может вернуть 404 если пользователь не существует)"
        },
        {
            "method": "POST",
            "url": f"{BASE_URL}/api/v1/preferences/1",
            "data": {"min_age": 20, "max_age": 30},
            "description": "POST preferences"
        },
        {
            "method": "POST",
            "url": f"{BASE_URL}/api/v1/profile/1",
            "data": {"name": "Test User", "age": 25, "bio": "Test bio"},
            "description": "POST profile"
        },
    ]
    
    results = []
    
    for endpoint in endpoints:
        try:
            print(f"\n[{endpoint['method']}] {endpoint['url']}")
            print(f"Описание: {endpoint['description']}")
            
            if endpoint['method'] == "GET":
                response = requests.get(endpoint['url'], timeout=5)
            elif endpoint['method'] == "POST":
                response = requests.post(
                    endpoint['url'],
                    json=endpoint['data'],
                    headers={"Content-Type": "application/json"},
                    timeout=5
                )
            
            status = response.status_code
            print(f"Статус: {status}")
            
            if status == 404:
                print("⚠️  404 Not Found - Роут не найден или ресурс не существует")
                results.append((endpoint['url'], False, "404 Not Found"))
            elif status in [200, 201]:
                print("✓ Успешно!")
                try:
                    print(f"Ответ: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
                except:
                    print(f"Ответ: {response.text[:100]}")
                results.append((endpoint['url'], True, status))
            elif status in [400, 422]:
                print("⚠️  Ошибка валидации (роут найден, но данные неверны)")
                try:
                    error = response.json()
                    print(f"Ошибка: {error}")
                except:
                    print(f"Текст ошибки: {response.text[:200]}")
                results.append((endpoint['url'], True, f"Validation error: {status}"))
            else:
                print(f"⚠️  Неожиданный статус: {status}")
                results.append((endpoint['url'], False, status))
                
        except requests.exceptions.ConnectionError:
            print("❌ Ошибка подключения - сервер не запущен!")
            results.append((endpoint['url'], False, "Connection Error"))
        except Exception as e:
            print(f"❌ Ошибка: {str(e)}")
            results.append((endpoint['url'], False, str(e)))
    
    print("\n" + "=" * 60)
    print("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("=" * 60)
    
    for url, success, status in results:
        status_icon = "✓" if success else "✗"
        print(f"{status_icon} {url} - {status}")
    
    # Подсчет
    successful = sum(1 for _, success, _ in results if success)
    total = len(results)
    print(f"\nВсего: {successful}/{total} тестов прошли успешно")
    
    return results

if __name__ == "__main__":
    test_endpoints()


